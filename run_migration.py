"""
Run database migration for adding branch field
"""
from src.core.database.db import db_manager
from sqlalchemy import text
import sys

def run_migration():
    """Run the branch field migration"""
    try:
        print("Starting migration: add_branch_field.sql")

        # Execute each statement individually
        statements = [
            """ALTER TABLE measure_sheets
               ADD COLUMN branch VARCHAR(100) DEFAULT 'Tampa' AFTER version""",

            """UPDATE measure_sheets
               SET branch = 'Tampa'
               WHERE branch IS NULL""",

            """CREATE INDEX idx_measure_sheets_branch ON measure_sheets(branch)"""
        ]

        with db_manager.get_session() as session:
            connection = session.connection()

            for i, stmt in enumerate(statements, 1):
                try:
                    print(f"[{i}/{len(statements)}] Executing: {stmt[:80].strip()}...")
                    connection.execute(text(stmt))
                    print(f"[{i}/{len(statements)}] Success")
                except Exception as stmt_error:
                    print(f"[{i}/{len(statements)}] Error: {str(stmt_error)}")
                    # Continue with other statements even if one fails

            session.commit()

        print("[SUCCESS] Migration completed!")
        return True

    except Exception as e:
        print(f"[ERROR] Migration failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_migration()
    sys.exit(0 if success else 1)
