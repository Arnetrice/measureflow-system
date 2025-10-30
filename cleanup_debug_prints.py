"""
Script to automatically remove debug print statements from codebase
"""

import re
import os
from pathlib import Path


def clean_debug_prints(file_path):
    """
    Remove debug print statements from a Python file

    Rules:
    1. Remove prints with emoji characters (🔍, 📊, 📄, ✅, ❌, ⚠️, 🔄, 📝, 📧, 📎, etc.)
    2. Remove prints containing "DEBUG" or "debug"
    3. Keep prints in exception handlers that start with "Error"
    4. Keep prints in __main__ test functions
    """

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content
    lines = content.split('\n')

    # Track if we're in a test function or __main__ block
    in_test_function = False

    cleaned_lines = []
    i = 0
    skip_next_if_else = False

    while i < len(lines):
        line = lines[i]

        # If previous line had an 'else:' or 'if' without content, don't skip this line
        if skip_next_if_else:
            skip_next_if_else = False
            cleaned_lines.append(line)
            i += 1
            continue

        # Check if entering/exiting test function or __main__
        if 'def test_' in line or 'if __name__' in line:
            in_test_function = True
        elif in_test_function and line and not line[0].isspace() and 'def ' in line:
            in_test_function = False

        # Check if this is a print statement to remove
        should_remove = False

        if 'print(' in line and not in_test_function:
            # Check for emoji characters
            emoji_pattern = r'[🔍📊📄✅❌⚠️🔄📝📧📎📏🗑️]'
            if re.search(emoji_pattern, line):
                should_remove = True

            # Check for DEBUG labels
            if 'DEBUG' in line or 'Debug:' in line:
                should_remove = True

            # Check for verbose status prints
            status_patterns = [
                'SUBMIT-FINAL ENDPOINT',
                'FINAL-MEASUREMENTS ENDPOINT',
                'Request data:',
                'Request payload:',
                'Looking for measure',
                'Testing.*PDF generation',
                'measure_sheet keys:',
                'measure_sheet\\[',
                'Creation result:',
                'Re-fetched',
                'Generating PDF:',
                'PDF generation result:',
                'PDF generated:',
                'PDF path exists:',
                'PDF file size:',
                'Sending email with PDF',
                'Status history recorded:',
                'Failed to record status history:',
                'Successfully updated.*measurements'
            ]

            for pattern in status_patterns:
                if re.search(pattern, line):
                    should_remove = True
                    break

            # DON'T remove actual error messages in exception handlers
            if 'Error' in line and ('except' in lines[max(0, i-3):i] or
                                   any('except' in l for l in lines[max(0, i-5):i])):
                should_remove = False

        if should_remove:
            # Check if previous line ends with 'else:' or 'if ...:' or 'try:'
            if i > 0 and len(cleaned_lines) > 0:
                prev_line = cleaned_lines[-1].strip()
                if prev_line.endswith('else:') or prev_line.endswith('try:') or (prev_line.endswith(':') and 'if ' in prev_line):
                    # Add a pass statement to keep syntax valid
                    indent = len(line) - len(line.lstrip())
                    cleaned_lines.append(' ' * indent + 'pass  # Debug print removed')
            # Skip this line
        else:
            cleaned_lines.append(line)

        i += 1

    cleaned_content = '\n'.join(cleaned_lines)

    # Count changes
    removed_count = len(lines) - len(cleaned_lines)

    return cleaned_content, removed_count, original_content != cleaned_content


def main():
    """Clean debug prints from all Python files"""

    files_to_clean = [
        'main.py',
        'src/core/database/measure_sheet_db.py',
        'src/core/email/notification_service.py'
    ]

    print("="*70)
    print("DEBUG PRINT CLEANUP SCRIPT")
    print("="*70)
    print("\nThis script will remove debug print statements from:")
    for f in files_to_clean:
        print(f"  - {f}")

    response = input("\nProceed with cleanup? (y/n): ")
    if response.lower() != 'y':
        print("Cleanup cancelled.")
        return

    total_removed = 0
    files_modified = 0

    for file_path in files_to_clean:
        if not os.path.exists(file_path):
            print(f"\n⚠️  File not found: {file_path}")
            continue

        print(f"\n📄 Processing: {file_path}")

        try:
            cleaned_content, removed_count, has_changes = clean_debug_prints(file_path)

            if has_changes:
                # Create backup
                backup_path = f"{file_path}.backup"
                with open(file_path, 'r', encoding='utf-8') as f:
                    with open(backup_path, 'w', encoding='utf-8') as backup:
                        backup.write(f.read())

                # Write cleaned content
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(cleaned_content)

                print(f"  ✅ Removed {removed_count} debug print lines")
                print(f"  💾 Backup saved: {backup_path}")
                total_removed += removed_count
                files_modified += 1
            else:
                print(f"  ℹ️  No debug prints found")

        except Exception as e:
            print(f"  ❌ Error processing file: {str(e)}")

    print("\n" + "="*70)
    print("CLEANUP SUMMARY")
    print("="*70)
    print(f"Files modified: {files_modified}")
    print(f"Total debug print lines removed: {total_removed}")
    print("\n✅ Cleanup complete!")
    print("\nNext steps:")
    print("1. Review the changes")
    print("2. Test your application")
    print("3. If everything works, delete the .backup files")
    print("4. If there are issues, restore from .backup files")
    print("="*70)


if __name__ == "__main__":
    main()
