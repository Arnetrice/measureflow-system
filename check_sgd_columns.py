from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    result = session.execute(text(
        "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
        "WHERE TABLE_NAME = 'measure_sheets' AND TABLE_SCHEMA = DATABASE() "
        "AND COLUMN_NAME LIKE 'sgd_same%' "
        "ORDER BY ORDINAL_POSITION"
    ))
    cols = [row[0] for row in result]
    print("SGD columns in database:")
    for col in cols:
        print(f"  - {col}")
