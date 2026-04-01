from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    query = text("""
        SELECT
            ms.sgd_same_material,
            ms.default_sgd_same_material,
            ms.sgd_same_glass_rating,
            ms.default_sgd_same_glass_rating,
            ms.sgd_same_glass_makeup,
            ms.default_sgd_same_glass_makeup,
            ms.sgd_same_glass_color,
            ms.default_sgd_same_glass_color,
            ms.sgd_same_privacy_glass,
            ms.default_sgd_same_privacy_glass,
            ms.sgd_same_tempered_glass,
            ms.default_sgd_same_tempered_glass,
            ms.sgd_same_hardware_finish,
            ms.default_sgd_same_hardware_finish,
            ms.sgd_same_frame_color,
            ms.default_sgd_same_frame_color,
            ms.sgd_same_finish,
            ms.default_sgd_same_finish
        FROM measure_sheets ms
        WHERE ms.measure_sheet_id = '34' OR ms.project_number = '34'
    """)

    result = session.execute(query).fetchone()

    field_names = [
        'sgd_same_material', 'default_sgd_same_material',
        'sgd_same_glass_rating', 'default_sgd_same_glass_rating',
        'sgd_same_glass_makeup', 'default_sgd_same_glass_makeup',
        'sgd_same_glass_color', 'default_sgd_same_glass_color',
        'sgd_same_privacy_glass', 'default_sgd_same_privacy_glass',
        'sgd_same_tempered_glass', 'default_sgd_same_tempered_glass',
        'sgd_same_hardware_finish', 'default_sgd_same_hardware_finish',
        'sgd_same_frame_color', 'default_sgd_same_frame_color',
        'sgd_same_finish', 'default_sgd_same_finish'
    ]

    print("SGD Fields from database (starting at index 0 in this query):")
    for i, (name, value) in enumerate(zip(field_names, result)):
        print(f"[{i}] {name}: {value}")
