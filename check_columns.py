"""Check if swing_handing and decorative_glass columns exist in measure_lines"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    connection = session.connection()
    result = connection.execute(text("""
        SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = 'measure_lines'
        AND COLUMN_NAME IN ('swing_handing', 'decorative_glass')
        ORDER BY COLUMN_NAME
    """))

    columns = result.fetchall()
    if columns:
        print("Columns found:")
        for col in columns:
            print(f"  - {col[0]}: {col[1]} (Nullable: {col[2]})")
    else:
        print("NO COLUMNS FOUND - swing_handing and decorative_glass do NOT exist in measure_lines table!")
