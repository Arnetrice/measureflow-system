"""Restore status management schema to database"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("=" * 60)
print("RESTORING STATUS MANAGEMENT SCHEMA")
print("=" * 60)

with db_manager.get_session() as session:
    connection = session.connection()

    try:
        # Check if final_measure_status column already exists
        result = connection.execute(text("DESCRIBE measure_sheets"))
        columns = [row[0] for row in result]

        if 'final_measure_status' not in columns:
            print("\n[RESTORE] Adding final_measure_status column...")
            connection.execute(text("""
                ALTER TABLE measure_sheets
                ADD COLUMN final_measure_status VARCHAR(50) DEFAULT 'Not Started'
            """))
            print("  [SUCCESS] Column added")
        else:
            print("\n[INFO] final_measure_status column already exists")

        # Check if status history table exists
        result = connection.execute(text("SHOW TABLES LIKE 'measure_sheet_status_history'"))
        table_exists = result.fetchone() is not None

        if not table_exists:
            print("\n[RESTORE] Creating measure_sheet_status_history table...")
            connection.execute(text("""
                CREATE TABLE measure_sheet_status_history (
                    history_id INT AUTO_INCREMENT PRIMARY KEY,
                    measure_sheet_id INT NOT NULL,
                    status_type ENUM('initial', 'final') NOT NULL,
                    old_status VARCHAR(50),
                    new_status VARCHAR(50) NOT NULL,
                    changed_by VARCHAR(100) NOT NULL,
                    changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (measure_sheet_id) REFERENCES measure_sheets(measure_sheet_id) ON DELETE CASCADE,
                    INDEX idx_measure_sheet (measure_sheet_id),
                    INDEX idx_status_type (status_type),
                    INDEX idx_changed_at (changed_at)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """))
            print("  [SUCCESS] Table created")
        else:
            print("\n[INFO] measure_sheet_status_history table already exists")

        session.commit()
        print("\n" + "=" * 60)
        print("[SUCCESS] Status management schema restored successfully")
        print("=" * 60)

    except Exception as e:
        session.rollback()
        print(f"\n[ERROR] Restore failed: {str(e)}")
        raise
