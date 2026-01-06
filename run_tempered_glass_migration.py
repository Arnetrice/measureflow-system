"""
Run the tempered glass migration
"""
import sys
import os
import io
from pathlib import Path

# Fix Windows console encoding to support emoji/unicode characters
if os.name == 'nt':  # Windows
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.db import db_manager
from sqlalchemy import text

def run_migration():
    """Execute the tempered glass migration"""

    try:
        # Read the migration file
        migration_file = Path(__file__).parent / "migrations" / "add_tempered_glass_20251117.sql"
        with open(migration_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # Split by semicolons and execute each statement
        # First, remove comment lines
        lines = [line for line in sql_content.split('\n') if not line.strip().startswith('--')]
        sql_cleaned = '\n'.join(lines)
        statements = [s.strip() for s in sql_cleaned.split(';') if s.strip()]

        print("Running tempered glass migration...")
        print(f"Found {len(statements)} statements to execute")
        print("=" * 60)

        for i, statement in enumerate(statements, 1):
            # Skip empty statements
            if not statement:
                continue

            print(f"\nExecuting statement {i}:")
            print(statement[:100] + "..." if len(statement) > 100 else statement)

            # Use a new session for each statement to avoid connection issues
            with db_manager.get_session() as session:
                connection = session.connection()
                try:
                    connection.execute(text(statement))
                    session.commit()
                    print("✓ Success")
                except Exception as err:
                    print(f"✗ Error: {err}")
                    if "Duplicate column name" in str(err):
                        print("  (Column already exists, skipping)")
                        session.rollback()
                    else:
                        raise

        print("\n" + "=" * 60)
        print("Migration completed successfully!")

        # Verify the changes
        print("\nVerifying changes...")
        with db_manager.get_session() as session:
            connection = session.connection()
            result = connection.execute(text("SHOW COLUMNS FROM measure_lines WHERE Field LIKE '%tempered%'"))
            ml_cols = result.fetchall()
            print(f"measure_lines tempered columns: {[col[0] for col in ml_cols]}")

            result = connection.execute(text("SHOW COLUMNS FROM measure_sheets WHERE Field LIKE '%tempered%'"))
            ms_cols = result.fetchall()
            print(f"measure_sheets tempered columns: {[col[0] for col in ms_cols]}")
            print(f"✓ Total: {len(ml_cols)} in measure_lines, {len(ms_cols)} in measure_sheets")

    except Exception as e:
        print(f"\nError running migration: {e}")
        raise

if __name__ == "__main__":
    run_migration()
