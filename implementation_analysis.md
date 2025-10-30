# Test 30 Data Restore Implementation - Complexity Analysis

## Current vs Required Functionality

### What We Have Now:
```python
# Creates a backup table with data
CREATE TABLE IF NOT EXISTS measure_sheets_backup (...);
INSERT INTO measure_sheets_backup VALUES (...);
```

### What Test 30 Needs:
```python
# Replace existing data with backup data
TRUNCATE TABLE measure_sheets;
INSERT INTO measure_sheets SELECT * FROM measure_sheets_backup;
```

## Implementation Complexity: **LOW to MEDIUM**

### Easy Parts (30 minutes):

1. **Modify Restore Logic**
   - Change restore to operate on main `measure_sheets` table instead of backup table
   - Add TRUNCATE before INSERT
   - This is straightforward SQL modification

2. **Update Backup SQL Format**
   - Change `CREATE TABLE measure_sheets_backup` → `CREATE TABLE IF NOT EXISTS measure_sheets`
   - Change `INSERT INTO measure_sheets_backup` → `INSERT INTO measure_sheets`
   - Just string replacements in backup generation

### Moderate Complexity Parts (1-2 hours):

3. **Handle Foreign Keys**
   - Disable foreign key checks during restore
   - Re-enable after restore completes
   - Required because truncating measure_sheets may conflict with:
     - measure_lines (child table)
     - measure_sheet_status_history (child table)

4. **Cascading Data Issues**
   - measure_sheets has child tables (measure_lines, status_history)
   - Options:
     - **A) Backup/restore ONLY measure_sheets** (easier, but incomplete)
     - **B) Backup/restore ALL related tables** (complete, but more work)

5. **Transaction Safety**
   - Wrap entire restore in transaction
   - TRUNCATE + INSERT must be atomic
   - Rollback if any errors occur

## Recommended Approach: **EASY VERSION (1 hour)**

### Implementation Plan:

```python
def restore_from_backup(backup_dir):
    with db_manager.get_session() as session:
        try:
            # 1. Disable foreign key checks
            session.execute(text("SET FOREIGN_KEY_CHECKS = 0"))

            # 2. Clear current data
            session.execute(text("TRUNCATE TABLE measure_sheets"))

            # 3. Read backup SQL and modify it
            with open(backup_file, 'r', encoding='utf-8') as f:
                sql_content = f.read()

            # 4. Replace backup table name with main table
            sql_content = sql_content.replace('measure_sheets_backup', 'measure_sheets')

            # 5. Execute INSERT statements (skip CREATE TABLE)
            for statement in sql_content.split(';'):
                if 'INSERT INTO' in statement and statement.strip():
                    session.execute(text(statement))

            # 6. Re-enable foreign key checks
            session.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

            session.commit()
            return True
        except Exception as e:
            session.rollback()
            return False
```

### What This Gives You:

✓ Restore measure_sheets data to any backup point
✓ Test 30 would work as expected
✓ Simple implementation (~50 lines of code)
⚠️ Does NOT restore child tables (measure_lines, status_history)
⚠️ Child data would be out of sync

## Complete Version (3-4 hours):

To restore EVERYTHING properly:

1. Backup all tables:
   - measure_sheets
   - measure_lines
   - measure_sheet_status_history

2. Restore in correct order:
   - Truncate child tables first (status_history, measure_lines)
   - Truncate parent table (measure_sheets)
   - Insert parent data
   - Insert child data

3. Handle dependencies:
   - Customers table (foreign key from measure_sheets)
   - Properties table
   - All related lookups

## My Recommendation:

### For Test 30 Specifically: **EASY VERSION**

Implement the simple version (1 hour) because:

1. Test 30 only checks measure_sheets table data
2. Test focuses on status changes (measure_status, final_measure_status)
3. Don't need full child table restoration for this test
4. Good enough for development/testing backup functionality

### For Production: **COMPLETE VERSION**

Implement full restoration (3-4 hours) because:

1. Real disaster recovery needs ALL data
2. Orphaned child records cause integrity issues
3. Status history should match measure sheet state
4. Line items must align with measure sheets

## Effort Summary:

| Implementation | Time | Lines of Code | Test 30 Pass? | Production Ready? |
|----------------|------|---------------|---------------|-------------------|
| Easy Version   | 1 hr | ~70 lines     | ✓ Yes         | ✗ No              |
| Complete Ver.  | 3-4 hr | ~200 lines   | ✓ Yes         | ✓ Yes             |

## Answer: **Not a heavy lift for Test 30**

The easy version is ~1 hour of work and would make Test 30 pass. The complete production-ready version is 3-4 hours.

Both are reasonable timeframes for implementation.
