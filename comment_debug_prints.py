"""
Script to comment out debug print statements instead of removing them
This is safer and won't break syntax
"""

import re
import os


def comment_debug_prints(file_path):
    """
    Comment out debug print statements from a Python file
    """

    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Track if we're in a test function or __main__ block
    in_test_function = False
    modified_count = 0

    for i, line in enumerate(lines):
        # Check if entering/exiting test function or __main__
        if 'def test_' in line or 'if __name__' in line:
            in_test_function = True
        elif in_test_function and line and not line[0].isspace() and 'def ' in line:
            in_test_function = False

        # Skip if already commented
        if line.strip().startswith('#'):
            continue

        # Skip test functions
        if in_test_function:
            continue

        # Check if this is a debug print to comment out
        should_comment = False

        if 'print(' in line:
            # Check for emoji characters
            emoji_pattern = r'[🔍📊📄✅❌⚠️🔄📝📧📎📏🗑️]'
            if re.search(emoji_pattern, line):
                should_comment = True

            # Check for DEBUG labels
            if 'DEBUG' in line or 'Debug:' in line:
                should_comment = True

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
                    should_comment = True
                    break

        if should_comment:
            # Get the indentation
            indent = len(line) - len(line.lstrip())
            # Comment out the line
            lines[i] = ' ' * indent + '# ' + line.lstrip()
            modified_count += 1

    return ''.join(lines), modified_count


def main():
    """Comment out debug prints from Python files"""

    files_to_clean = [
        'main.py',
        'src/core/database/measure_sheet_db.py',
        'src/core/email/notification_service.py'
    ]

    print("="*70)
    print("DEBUG PRINT COMMENT SCRIPT")
    print("="*70)
    print("\nThis script will COMMENT OUT (not remove) debug prints from:")
    for f in files_to_clean:
        print(f"  - {f}")
    print("\nThis is safer and won't break syntax!")

    response = input("\nProceed? (y/n): ")
    if response.lower() != 'y':
        print("Cancelled.")
        return

    total_commented = 0
    files_modified = 0

    for file_path in files_to_clean:
        if not os.path.exists(file_path):
            print(f"\n⚠️  File not found: {file_path}")
            continue

        print(f"\n📄 Processing: {file_path}")

        try:
            cleaned_content, commented_count = comment_debug_prints(file_path)

            if commented_count > 0:
                # Write cleaned content
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(cleaned_content)

                print(f"  ✅ Commented out {commented_count} debug print lines")
                total_commented += commented_count
                files_modified += 1
            else:
                print(f"  ℹ️  No debug prints found")

        except Exception as e:
            print(f"  ❌ Error: {str(e)}")

    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"Files modified: {files_modified}")
    print(f"Debug prints commented out: {total_commented}")
    print("\n✅ Complete! Debug prints are now commented out.")
    print("Your code syntax is preserved.")
    print("="*70)


if __name__ == "__main__":
    main()
