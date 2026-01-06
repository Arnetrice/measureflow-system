#!/usr/bin/env python3
"""
Backup script for Status Management System
Creates backups before implementing status management changes
"""

import sys
import os
from datetime import datetime
from src.core.database.db import DatabaseManager
from sqlalchemy import text

def create_backup():
    """Create backup of current database state"""
    print("[BACKUP] Creating backup of current database state...")

    backup_dir = f"backups/status_management_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.makedirs(backup_dir, exist_ok=True)

    db_manager = DatabaseManager()

    with db_manager.get_session() as session:
        connection = session.connection()

        try:
            # Backup measure_sheets table
            print("[BACKUP] Backing up measure_sheets table...")
            measure_sheets_data = connection.execute(text("SELECT * FROM measure_sheets")).fetchall()

            with open(f"{backup_dir}/measure_sheets_backup.sql", "w", encoding='utf-8') as f:
                f.write("-- Measure Sheets Table Backup\n")
                f.write("-- Created: " + datetime.now().isoformat() + "\n\n")

                # Write table structure
                f.write("CREATE TABLE IF NOT EXISTS measure_sheets_backup (\n")
                columns = connection.execute(text("DESCRIBE measure_sheets")).fetchall()
                for i, col in enumerate(columns):
                    comma = "," if i < len(columns) - 1 else ""
                    f.write(f"    {col[0]} {col[1]}{comma}\n")
                f.write(");\n\n")

                # Write data
                for row in measure_sheets_data:
                    values = ", ".join([f"'{str(val)}'" if val is not None else "NULL" for val in row])
                    f.write(f"INSERT INTO measure_sheets_backup VALUES ({values});\n")

            print(f"[SUCCESS] Backup created successfully in {backup_dir}")
            return backup_dir

        except Exception as e:
            print(f"[ERROR] Backup failed: {str(e)}")
            return None

def restore_from_backup(backup_dir):
    """Restore from backup directory"""
    print(f"[RESTORE] Restoring from backup: {backup_dir}")

    if not os.path.exists(backup_dir):
        print(f"[ERROR] Backup directory not found: {backup_dir}")
        return False

    db_manager = DatabaseManager()

    with db_manager.get_session() as session:
        connection = session.connection()

        try:
            # Read and execute backup SQL
            backup_file = f"{backup_dir}/measure_sheets_backup.sql"
            if os.path.exists(backup_file):
                with open(backup_file, "r", encoding='utf-8') as f:
                    sql_content = f.read()

                # Execute the backup SQL
                for statement in sql_content.split(';'):
                    if statement.strip():
                        connection.execute(text(statement))

                session.commit()
                print("[SUCCESS] Restore completed successfully")
                return True
            else:
                print(f"[ERROR] Backup file not found: {backup_file}")
                return False

        except Exception as e:
            session.rollback()
            print(f"[ERROR] Restore failed: {str(e)}")
            return False

def revert_status_management_changes():
    """Revert status management changes"""
    print("[REVERT] Reverting status management changes...")

    db_manager = DatabaseManager()

    with db_manager.get_session() as session:
        connection = session.connection()

        try:
            # Check if final_measure_status column exists
            result = connection.execute(text("DESCRIBE measure_sheets"))
            columns = [row[0] for row in result]

            if 'final_measure_status' in columns:
                print("[REVERT] Removing final_measure_status column...")
                connection.execute(text("ALTER TABLE measure_sheets DROP COLUMN final_measure_status"))
            else:
                print("[INFO] final_measure_status column does not exist, skipping...")

            # Drop status history table if it exists
            print("[REVERT] Dropping measure_sheet_status_history table...")
            connection.execute(text("DROP TABLE IF EXISTS measure_sheet_status_history"))

            session.commit()
            print("[SUCCESS] Status management changes reverted successfully")
            return True

        except Exception as e:
            session.rollback()
            print(f"[ERROR] Revert failed: {str(e)}")
            return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "backup":
            create_backup()
        elif command == "revert":
            revert_status_management_changes()
        elif command == "restore" and len(sys.argv) > 2:
            restore_from_backup(sys.argv[2])
        else:
            print("Usage:")
            print("  python backup_status_management.py backup")
            print("  python backup_status_management.py revert")
            print("  python backup_status_management.py restore <backup_dir>")
    else:
        print("Status Management Backup Utility")
        print("Commands:")
        print("  backup  - Create backup of current state")
        print("  revert  - Revert status management changes")
        print("  restore - Restore from backup directory")










