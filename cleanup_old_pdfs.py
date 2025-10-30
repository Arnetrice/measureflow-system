#!/usr/bin/env python3
"""
Daily PDF Cleanup Script
Deletes PDFs older than 24 hours from temp/ and pdfs/ folders

This script should be run daily via:
- Windows Task Scheduler
- Cron job (Linux/Mac)
- Manual execution

Usage:
    python cleanup_old_pdfs.py [--hours HOURS] [--dry-run]

Options:
    --hours HOURS    Delete PDFs older than HOURS (default: 24)
    --dry-run        Show what would be deleted without actually deleting
"""

import os
import time
import glob
import argparse
from datetime import datetime, timedelta


def cleanup_old_pdfs(directories=None, max_age_hours=24, dry_run=False):
    """
    Delete PDF files older than max_age_hours from specified directories

    Args:
        directories: List of directories to clean (default: ['temp', 'pdfs'])
        max_age_hours: Maximum age in hours before deletion (default: 24)
        dry_run: If True, only show what would be deleted without deleting

    Returns:
        dict with counts of files processed
    """
    if directories is None:
        directories = ['temp', 'pdfs']

    # Calculate cutoff time
    cutoff_time = time.time() - (max_age_hours * 3600)
    cutoff_datetime = datetime.fromtimestamp(cutoff_time)

    results = {
        'total_scanned': 0,
        'total_deleted': 0,
        'total_kept': 0,
        'errors': 0,
        'deleted_files': [],
        'kept_files': []
    }

    print(f"🧹 PDF Cleanup Script")
    print(f"   Cutoff time: {cutoff_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Max age: {max_age_hours} hours")
    print(f"   Dry run: {dry_run}")
    print(f"   Directories: {', '.join(directories)}")
    print()

    for directory in directories:
        if not os.path.exists(directory):
            print(f"⚠️  Directory not found: {directory}")
            continue

        print(f"📁 Scanning {directory}/")

        # Get all PDF files
        pdf_pattern = os.path.join(directory, "*.pdf")
        pdf_files = glob.glob(pdf_pattern)

        for pdf_path in pdf_files:
            results['total_scanned'] += 1

            try:
                # Get file modification time
                file_mtime = os.path.getmtime(pdf_path)
                file_age_hours = (time.time() - file_mtime) / 3600
                file_datetime = datetime.fromtimestamp(file_mtime)

                # Check if file is older than cutoff
                if file_mtime < cutoff_time:
                    if dry_run:
                        print(f"   [DRY RUN] Would delete: {os.path.basename(pdf_path)} "
                              f"(age: {file_age_hours:.1f}h, modified: {file_datetime.strftime('%Y-%m-%d %H:%M:%S')})")
                        results['deleted_files'].append(pdf_path)
                    else:
                        os.remove(pdf_path)
                        print(f"   ✅ Deleted: {os.path.basename(pdf_path)} "
                              f"(age: {file_age_hours:.1f}h)")
                        results['deleted_files'].append(pdf_path)
                    results['total_deleted'] += 1
                else:
                    results['total_kept'] += 1
                    results['kept_files'].append(pdf_path)

            except Exception as e:
                print(f"   ❌ Error processing {os.path.basename(pdf_path)}: {str(e)}")
                results['errors'] += 1

        print()

    # Print summary
    print("=" * 60)
    print("📊 Cleanup Summary")
    print("=" * 60)
    print(f"   Total PDFs scanned:  {results['total_scanned']}")
    print(f"   PDFs deleted:        {results['total_deleted']}")
    print(f"   PDFs kept:           {results['total_kept']}")
    print(f"   Errors:              {results['errors']}")
    print()

    if dry_run and results['total_deleted'] > 0:
        print("ℹ️  This was a dry run. No files were actually deleted.")
        print("   Run without --dry-run to perform actual deletion.")

    return results


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Clean up old PDF files from temp and pdfs directories'
    )
    parser.add_argument(
        '--hours',
        type=int,
        default=24,
        help='Delete PDFs older than this many hours (default: 24)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be deleted without actually deleting'
    )
    parser.add_argument(
        '--dirs',
        nargs='+',
        default=['temp', 'pdfs'],
        help='Directories to clean (default: temp pdfs)'
    )

    args = parser.parse_args()

    try:
        results = cleanup_old_pdfs(
            directories=args.dirs,
            max_age_hours=args.hours,
            dry_run=args.dry_run
        )

        # Exit with error code if there were errors
        if results['errors'] > 0:
            exit(1)

    except KeyboardInterrupt:
        print("\n⚠️  Cleanup interrupted by user")
        exit(130)
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        exit(1)


if __name__ == "__main__":
    main()
