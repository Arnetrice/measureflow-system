"""
Check branch value for measure sheet 1001
"""
from src.core.database.db import db_manager
from sqlalchemy import text

def check_branch():
    """Check branch for measure sheet 1001"""
    try:
        with db_manager.get_session() as session:
            connection = session.connection()

            result = connection.execute(text("""
                SELECT measure_sheet_id, branch, project_number, version
                FROM measure_sheets
                WHERE measure_sheet_id = 1001
            """))

            row = result.fetchone()

            if row:
                print(f"Measure Sheet ID: {row[0]}")
                print(f"Branch: {row[1]}")
                print(f"Project Number: {row[2]}")
                print(f"Version: {row[3]}")
            else:
                print("Measure sheet 1001 not found")

    except Exception as e:
        print(f"[ERROR] Check failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_branch()
