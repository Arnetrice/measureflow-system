# Test 30 - Implementation Note

## Status: NOT IMPLEMENTED - Requires Data Restoration Feature

### Current Limitation:
The `backup_status_management.py` restore function currently only recreates the database schema (columns and tables) but does NOT restore actual data to previous states. It creates a new table called `measure_sheets_backup` instead of replacing data in the main `measure_sheets` table.

### What Needs to be Implemented:
Modify `restore_from_backup()` function in `backup_status_management.py` to:

1. **Disable foreign key checks** before truncation
2. **Truncate the main `measure_sheets` table** (delete all current data)
3. **Read backup SQL file** and replace table name references
4. **Insert backup data** into the main table (not a backup table)
5. **Re-enable foreign key checks** after completion
6. **Wrap in transaction** for rollback safety

### Implementation Code (Easy Version - 1 hour):

```python
def restore_from_backup(backup_dir):
    """Restore measure_sheets data from backup directory"""
    print(f"[RESTORE] Restoring from backup: {backup_dir}")

    if not os.path.exists(backup_dir):
        print(f"[ERROR] Backup directory not found: {backup_dir}")
        return False

    db_manager = DatabaseManager()

    with db_manager.get_session() as session:
        connection = session.connection()

        try:
            # Read backup SQL file
            backup_file = f"{backup_dir}/measure_sheets_backup.sql"
            if not os.path.exists(backup_file):
                print(f"[ERROR] Backup file not found: {backup_file}")
                return False

            with open(backup_file, "r", encoding='utf-8') as f:
                sql_content = f.read()

            # Disable foreign key checks
            print("[RESTORE] Disabling foreign key checks...")
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 0"))

            # Truncate main table
            print("[RESTORE] Clearing current measure_sheets data...")
            connection.execute(text("TRUNCATE TABLE measure_sheets"))

            # Replace backup table name with main table name
            sql_content = sql_content.replace('measure_sheets_backup', 'measure_sheets')

            # Execute INSERT statements (skip CREATE TABLE)
            print("[RESTORE] Inserting backup data...")
            for statement in sql_content.split(';'):
                statement = statement.strip()
                if statement and 'INSERT INTO' in statement:
                    connection.execute(text(statement))

            # Re-enable foreign key checks
            print("[RESTORE] Re-enabling foreign key checks...")
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

            session.commit()
            print("[SUCCESS] Restore completed successfully")
            return True

        except Exception as e:
            session.rollback()
            print(f"[ERROR] Restore failed: {str(e)}")
            return False
```

### Test 30 Expected Behavior After Implementation:

**Setup:**
- Backup 1 at Time 1: measure_sheets has 51 records, MS-1003 is Draft, MS-1000 is Not Started
- Make changes: Finalize MS-1003, Complete MS-1000
- Backup 2 at Time 2: measure_sheets has 51 records, MS-1003 is Finalized, MS-1000 is Completed
- Create new measure sheet MS-1082 (total now 52 records)

**After Restore from Backup 1:**
- ✓ MS-1003 should be Draft again (not Finalized)
- ✓ MS-1000 should be Not Started (not Completed)
- ✓ MS-1082 should NOT exist (total back to 51 records)

**After Restore from Backup 2:**
- ✓ MS-1003 should be Finalized
- ✓ MS-1000 should be Completed
- ✓ MS-1082 should NOT exist (total still 51 records)

### Estimated Effort:
- **Easy Version (measure_sheets only):** 1 hour
- **Complete Version (all related tables):** 3-4 hours

### Known Limitation of Easy Version:
- Only restores `measure_sheets` table
- Child tables (`measure_lines`, `measure_sheet_status_history`) will be out of sync
- Orphaned records may exist in child tables
- **Good for:** Testing, development, this specific test case
- **Not good for:** Production disaster recovery

### Production-Ready Enhancement:
For production use, implement full restoration including:
1. `measure_sheets` (parent table)
2. `measure_lines` (child table - line items)
3. `measure_sheet_status_history` (child table - audit trail)
4. Restore in correct order to maintain referential integrity

---

## Complete Version Implementation (3-4 hours)

### Step 1: Update Backup Function to Include All Tables

```python
def create_backup():
    """Create backup of current database state - ALL TABLES"""
    print("[BACKUP] Creating backup of current database state...")

    backup_dir = f"backups/status_management_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.makedirs(backup_dir, exist_ok=True)

    db_manager = DatabaseManager()

    with db_manager.get_session() as session:
        connection = session.connection()

        try:
            # Define tables to backup in dependency order (children first for restore)
            tables_to_backup = [
                'measure_sheet_status_history',
                'measure_lines',
                'measure_sheets'
            ]

            for table_name in tables_to_backup:
                print(f"[BACKUP] Backing up {table_name} table...")

                # Get table structure
                columns_result = connection.execute(text(f"DESCRIBE {table_name}")).fetchall()

                # Get table data
                data_result = connection.execute(text(f"SELECT * FROM {table_name}")).fetchall()

                # Write backup file for this table
                with open(f"{backup_dir}/{table_name}_backup.sql", "w", encoding='utf-8') as f:
                    f.write(f"-- {table_name} Table Backup\n")
                    f.write(f"-- Created: {datetime.now().isoformat()}\n\n")

                    # Write CREATE TABLE statement
                    f.write(f"CREATE TABLE IF NOT EXISTS {table_name}_backup (\n")
                    for i, col in enumerate(columns_result):
                        comma = "," if i < len(columns_result) - 1 else ""
                        f.write(f"    {col[0]} {col[1]}{comma}\n")
                    f.write(");\n\n")

                    # Write INSERT statements
                    for row in data_result:
                        values = ", ".join([f"'{str(val)}'" if val is not None else "NULL" for val in row])
                        f.write(f"INSERT INTO {table_name}_backup VALUES ({values});\n")

                print(f"[BACKUP] {table_name}: {len(data_result)} records backed up")

            print(f"[SUCCESS] Backup created successfully in {backup_dir}")
            return backup_dir

        except Exception as e:
            print(f"[ERROR] Backup failed: {str(e)}")
            return None
```

### Step 2: Complete Restore Function

```python
def restore_from_backup(backup_dir):
    """Restore ALL data from backup directory - PRODUCTION VERSION"""
    print(f"[RESTORE] Restoring from backup: {backup_dir}")

    if not os.path.exists(backup_dir):
        print(f"[ERROR] Backup directory not found: {backup_dir}")
        return False

    db_manager = DatabaseManager()

    with db_manager.get_session() as session:
        connection = session.connection()

        try:
            # Tables to restore in correct order (children first for truncation)
            tables_to_restore = [
                'measure_sheet_status_history',  # Child table 1
                'measure_lines',                 # Child table 2
                'measure_sheets'                 # Parent table
            ]

            # Step 1: Disable foreign key checks
            print("[RESTORE] Disabling foreign key checks...")
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 0"))

            # Step 2: Truncate all tables (children first)
            print("[RESTORE] Clearing current data...")
            for table_name in tables_to_restore:
                print(f"  - Truncating {table_name}...")
                connection.execute(text(f"TRUNCATE TABLE {table_name}"))

            # Step 3: Restore data from backup files (reverse order - parent first)
            for table_name in reversed(tables_to_restore):
                backup_file = f"{backup_dir}/{table_name}_backup.sql"

                if not os.path.exists(backup_file):
                    print(f"[WARNING] Backup file not found: {backup_file}, skipping...")
                    continue

                print(f"[RESTORE] Restoring {table_name}...")

                with open(backup_file, "r", encoding='utf-8') as f:
                    sql_content = f.read()

                # Replace backup table name with main table name
                sql_content = sql_content.replace(f'{table_name}_backup', table_name)

                # Execute INSERT statements (skip CREATE TABLE)
                insert_count = 0
                for statement in sql_content.split(';'):
                    statement = statement.strip()
                    if statement and 'INSERT INTO' in statement:
                        connection.execute(text(statement))
                        insert_count += 1

                print(f"  - Restored {insert_count} records to {table_name}")

            # Step 4: Re-enable foreign key checks
            print("[RESTORE] Re-enabling foreign key checks...")
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

            # Step 5: Commit transaction
            session.commit()
            print("[SUCCESS] Restore completed successfully")

            # Step 6: Verify restoration
            print("\n[VERIFY] Checking restored data...")
            for table_name in reversed(tables_to_restore):
                result = connection.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                count = result.scalar()
                print(f"  - {table_name}: {count} records")

            return True

        except Exception as e:
            session.rollback()
            print(f"[ERROR] Restore failed: {str(e)}")
            print("[ROLLBACK] All changes have been rolled back")
            return False
```

### Step 3: Helper Function to Compare Backups

```python
def compare_backups(backup_dir1, backup_dir2):
    """Compare two backups to see what changed"""
    print(f"Comparing backups:\n  Time 1: {backup_dir1}\n  Time 2: {backup_dir2}\n")

    tables = ['measure_sheets', 'measure_lines', 'measure_sheet_status_history']

    for table in tables:
        file1 = f"{backup_dir1}/{table}_backup.sql"
        file2 = f"{backup_dir2}/{table}_backup.sql"

        if os.path.exists(file1) and os.path.exists(file2):
            with open(file1, 'r', encoding='utf-8') as f1:
                lines1 = [l for l in f1.readlines() if 'INSERT INTO' in l]
            with open(file2, 'r', encoding='utf-8') as f2:
                lines2 = [l for l in f2.readlines() if 'INSERT INTO' in l]

            print(f"{table}:")
            print(f"  Time 1: {len(lines1)} records")
            print(f"  Time 2: {len(lines2)} records")
            print(f"  Difference: {len(lines2) - len(lines1):+d} records\n")
```

### Step 4: Usage Examples

```python
# Example usage in main block
if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "backup":
            create_backup()
        elif command == "revert":
            revert_status_management_changes()
        elif command == "restore" and len(sys.argv) > 2:
            restore_from_backup(sys.argv[2])
        elif command == "compare" and len(sys.argv) > 3:
            compare_backups(sys.argv[2], sys.argv[3])
        else:
            print("Usage:")
            print("  python backup_status_management.py backup")
            print("  python backup_status_management.py revert")
            print("  python backup_status_management.py restore <backup_dir>")
            print("  python backup_status_management.py compare <backup_dir1> <backup_dir2>")
```

### Production Implementation Checklist:

- [ ] Update `create_backup()` to backup all 3 tables
- [ ] Update `restore_from_backup()` with complete restoration logic
- [ ] Add `compare_backups()` helper function
- [ ] Test with sample data:
  - [ ] Create backup 1
  - [ ] Modify data
  - [ ] Create backup 2
  - [ ] Restore to backup 1
  - [ ] Verify all tables reverted
  - [ ] Restore to backup 2
  - [ ] Verify all tables at Time 2 state
- [ ] Handle edge cases:
  - [ ] Empty tables
  - [ ] Missing backup files
  - [ ] Corrupted SQL files
  - [ ] Foreign key constraint violations
- [ ] Add logging for production debugging
- [ ] Add backup metadata (timestamp, user, reason)

### Files to Modify:
- `backup_status_management.py` - Update `create_backup()` and `restore_from_backup()` functions

### Test Verification:
After implementation, run:
```bash
# Create backups
python backup_status_management.py backup  # Time 1
# Make changes to database
python backup_status_management.py backup  # Time 2
# Make more changes
python backup_status_management.py restore backups/status_management_[Time1]
# Verify data reverted to Time 1 state
```

---

**Implementation Priority:** Medium
**Complexity:** Low to Medium
**Blocks Test:** Test 30 - Multiple Backups
