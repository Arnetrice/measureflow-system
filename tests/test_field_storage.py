"""
Test script to verify frame_depth, track_depth, and cutdown fields are being stored in the database
"""
from src.core.database.db import db_manager
from sqlalchemy import text

def test_field_storage():
    """Check if frame_depth, track_depth, cutdown_required, and cutdown_height are being stored"""

    print("=" * 80)
    print("TESTING FIELD STORAGE IN measure_lines TABLE")
    print("=" * 80)

    with db_manager.get_session() as session:
        connection = session.connection()

        # Test 1: Check if columns exist in the table
        print("\n1. Checking if columns exist in measure_lines table...")
        result = connection.execute(text("""
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = 'measure_lines'
            AND COLUMN_NAME IN ('frame_depth', 'track_depth', 'cutdown_required', 'cutdown_height')
            ORDER BY COLUMN_NAME
        """))

        columns = result.fetchall()
        if columns:
            print("[OK] Columns found:")
            for col in columns:
                print(f"  - {col[0]}: {col[1]} (Nullable: {col[2]})")
        else:
            print("[ERROR] NO COLUMNS FOUND! The fields may not exist in the database.")
            return

        # Test 2: Check for any non-null values
        print("\n2. Checking for non-null values in these fields...")
        result = connection.execute(text("""
            SELECT
                COUNT(*) as total_rows,
                COUNT(frame_depth) as frame_depth_count,
                COUNT(track_depth) as track_depth_count,
                COUNT(cutdown_required) as cutdown_required_count,
                COUNT(cutdown_height) as cutdown_height_count
            FROM measure_lines
        """))

        counts = result.fetchone()
        print(f"Total rows in measure_lines: {counts[0]}")
        print(f"Rows with frame_depth: {counts[1]} ({counts[1]/counts[0]*100:.1f}%)" if counts[0] > 0 else "No rows")
        print(f"Rows with track_depth: {counts[2]} ({counts[2]/counts[0]*100:.1f}%)" if counts[0] > 0 else "No rows")
        print(f"Rows with cutdown_required: {counts[3]} ({counts[3]/counts[0]*100:.1f}%)" if counts[0] > 0 else "No rows")
        print(f"Rows with cutdown_height: {counts[4]} ({counts[4]/counts[0]*100:.1f}%)" if counts[0] > 0 else "No rows")

        # Test 3: Show sample data by product type
        print("\n3. Sample data by product type...")
        result = connection.execute(text("""
            SELECT
                measure_sheet_id,
                line_item_number,
                product_type,
                frame_depth,
                track_depth,
                cutdown_required,
                cutdown_height,
                measure_type
            FROM measure_lines
            WHERE product_type IN ('Swing Door', 'Specialty Door', 'Sliding Glass Door')
            ORDER BY measure_sheet_id DESC, line_item_number
            LIMIT 20
        """))

        rows = result.fetchall()
        if rows:
            print("\n{:<8} {:<4} {:<20} {:<12} {:<12} {:<16} {:<14} {:<10}".format(
                "Sheet", "Line", "Product Type", "Frame Depth", "Track Depth", "Cutdown Req?", "Cutdown Hgt", "Type"
            ))
            print("-" * 110)
            for row in rows:
                sheet_id = row[0]
                line_num = row[1]
                prod_type = row[2] or "N/A"
                frame_d = f"{row[3]:.2f}" if row[3] is not None else "NULL"
                track_d = f"{row[4]:.2f}" if row[4] is not None else "NULL"
                cutdown_r = "Yes" if row[5] == 1 else ("No" if row[5] == 0 else "NULL")
                cutdown_h = str(row[6]) if row[6] is not None else "NULL"
                measure_t = row[7] or "N/A"

                print("{:<8} {:<4} {:<20} {:<12} {:<12} {:<16} {:<14} {:<10}".format(
                    sheet_id, line_num, prod_type, frame_d, track_d, cutdown_r, cutdown_h, measure_t
                ))
        else:
            print("No door line items found in the database.")

        # Test 4: Check for recent entries (last 5 measure sheets)
        print("\n4. Checking most recent measure sheets...")
        result = connection.execute(text("""
            SELECT measure_sheet_id
            FROM measure_sheets
            ORDER BY created_at DESC
            LIMIT 5
        """))

        recent_sheets = [row[0] for row in result.fetchall()]

        if recent_sheets:
            print(f"Most recent measure sheet IDs: {', '.join(map(str, recent_sheets))}")

            for sheet_id in recent_sheets:
                result = connection.execute(text("""
                    SELECT
                        line_item_number,
                        product_type,
                        frame_depth,
                        track_depth,
                        cutdown_required,
                        cutdown_height
                    FROM measure_lines
                    WHERE measure_sheet_id = :sheet_id
                    ORDER BY line_item_number
                """), {"sheet_id": sheet_id})

                lines = result.fetchall()
                if lines:
                    print(f"\n  Sheet {sheet_id} ({len(lines)} line items):")
                    for line in lines:
                        has_data = any([
                            line[2] is not None,  # frame_depth
                            line[3] is not None,  # track_depth
                            line[4] is not None,  # cutdown_required
                            line[5] is not None   # cutdown_height
                        ])
                        status = "[HAS DATA]" if has_data else "[ALL NULL]"
                        print(f"    Line {line[0]}: {line[1]:<20} - {status}")

        print("\n" + "=" * 80)
        print("TEST COMPLETE")
        print("=" * 80)

if __name__ == "__main__":
    test_field_storage()
