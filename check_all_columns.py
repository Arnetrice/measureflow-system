"""Check all columns in measure_lines table"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    connection = session.connection()
    result = connection.execute(text("""
        SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = 'measure_lines'
        ORDER BY ORDINAL_POSITION
    """))

    columns = result.fetchall()
    print(f"Total columns in measure_lines: {len(columns)}\n")
    for col in columns:
        print(f"{col[0]:<30} {col[1]:<20} Nullable: {col[2]}")
