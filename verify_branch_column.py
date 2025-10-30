"""
Verify that the branch column was added successfully
"""
from src.core.database.db import db_manager
from sqlalchemy import text

def verify_branch_column():
    """Check if branch column exists in measure_sheets table"""
    try:
        with db_manager.get_session() as session:
            connection = session.connection()

            # Check if column exists
            result = connection.execute(text("""
                SELECT COLUMN_NAME, DATA_TYPE, COLUMN_DEFAULT
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_NAME = 'measure_sheets' AND COLUMN_NAME = 'branch'
            """))

            row = result.fetchone()

            if row:
                print(f"[SUCCESS] Branch column exists!")
                print(f"  Column Name: {row[0]}")
                print(f"  Data Type: {row[1]}")
                print(f"  Default Value: {row[2]}")

                # Check how many records have the default value
                count_result = connection.execute(text("""
                    SELECT COUNT(*) as total,
                           SUM(CASE WHEN branch = 'Tampa' THEN 1 ELSE 0 END) as tampa_count
                    FROM measure_sheets
                """))
                count_row = count_result.fetchone()
                print(f"\n[INFO] Total measure sheets: {count_row[0]}")
                print(f"[INFO] Measure sheets with 'Tampa' branch: {count_row[1]}")

                return True
            else:
                print("[ERROR] Branch column does not exist!")
                return False

    except Exception as e:
        print(f"[ERROR] Verification failed: {str(e)}")
        return False

if __name__ == "__main__":
    verify_branch_column()
