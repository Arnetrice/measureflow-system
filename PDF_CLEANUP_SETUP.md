# PDF Cleanup Strategy Documentation

## ⚠️ IMPORTANT: Fully Automated - No Manual Setup Required!

**The PDF cleanup is now 100% automated and built into the application.**
- ✅ **No Task Scheduler setup needed**
- ✅ **Works automatically in any environment** (Windows, Linux, Docker)
- ✅ **Zero configuration** - just deploy and run
- ✅ **Starts automatically** when the app starts

## Overview
This project implements a comprehensive PDF cleanup strategy to prevent temporary PDFs from accumulating on disk.

## Why PDFs Are Stored Temporarily
- PDFs are **generated on-demand** from database data
- Stored briefly in `temp/` folder for user download
- **No permanent storage needed** - PDFs can be regenerated anytime
- Database contains all source data

## Three-Tier Cleanup Strategy

### 1. **Immediate Cleanup (Per Measure Sheet)**
When generating a new PDF for a measure sheet:
- Automatically deletes old PDFs for the **same** measure sheet ID
- Prevents duplicate versions from accumulating
- **Location**: `src/core/pdf/measure_sheet_pdf.py:_cleanup_old_pdfs()`

### 2. **Post-Download Cleanup (5 seconds)**
After user downloads a PDF:
- Background task deletes the PDF after 5 seconds
- Gives browser time to complete download
- **Location**: `main.py:delete_pdf_after_delay()`

### 3. **Daily Cleanup (24 hours) - FULLY AUTOMATED**
Safety net for orphaned PDFs:
- Deletes all PDFs older than 24 hours
- Catches PDFs not cleaned by other methods
- **Runs automatically** at 2:00 AM daily via APScheduler
- **Built into app** - no manual setup required
- **Location**: `main.py:scheduled_pdf_cleanup()`

---

## Setup Instructions

### ✅ Default: Automatic (Built-In Scheduler)

**No setup required!** The PDF cleanup scheduler is built into the FastAPI application.

When you start the server, you'll see:
```
🚀 Initializing automated PDF cleanup scheduler...
✅ PDF cleanup scheduler started successfully
   → Daily cleanup scheduled for 2:00 AM
   → PDFs older than 24 hours will be deleted automatically
```

That's it! The cleanup runs automatically every day at 2:00 AM.

---

### ⚙️ Alternative: Windows Task Scheduler Setup (Optional)

**Note**: This is NOT needed if you're using the built-in scheduler above.
Only use Task Scheduler if you want cleanup to run even when the app is stopped.

1. **Open Task Scheduler**
   - Press `Win + R`, type `taskschd.msc`, press Enter

2. **Create New Task**
   - Click "Create Basic Task..."
   - Name: `STH ERP PDF Cleanup`
   - Description: `Deletes PDF files older than 24 hours from temp and pdfs folders`

3. **Set Trigger**
   - Trigger: Daily
   - Start: 2:00 AM (or any off-hours time)
   - Recur every: 1 days

4. **Set Action**
   - Action: Start a program
   - Program/script: `C:\Python312\Projects\STH_ERP_V2\run_cleanup.bat`
   - Start in: `C:\Python312\Projects\STH_ERP_V2`

5. **Configure Settings**
   - ✅ Run whether user is logged on or not
   - ✅ Run with highest privileges
   - ⚠️ If task fails, restart every 1 hour (up to 3 times)

---

## Manual Cleanup

### Test Run (Dry Run)
See what would be deleted without actually deleting:
```bash
cd C:\Python312\Projects\STH_ERP_V2
python cleanup_old_pdfs.py --dry-run
```

### Delete PDFs older than 24 hours
```bash
python cleanup_old_pdfs.py --hours 24
```

### Delete PDFs older than 1 hour (more aggressive)
```bash
python cleanup_old_pdfs.py --hours 1
```

### Custom directories
```bash
python cleanup_old_pdfs.py --dirs temp pdfs backups
```

---

## How It Works

### PDF Generation Flow
1. User requests PDF (Initial or Final Measure Sheet)
2. System fetches data from database
3. PDF generated in `temp/` with timestamp: `final_measure_sheet_1001_20251028_143015.pdf`
4. User downloads PDF
5. Background task deletes PDF after 5 seconds
6. Daily cleanup catches any missed files

### File Naming Convention
```
{type}_measure_sheet_{id}_{timestamp}.pdf
```
Examples:
- `initial_measure_sheet_1001_20251028_143015.pdf`
- `final_measure_sheet_1087_20251026_203243.pdf`

---

## Monitoring

### Check Cleanup Logs
The cleanup script prints detailed logs:
```
🧹 PDF Cleanup Script
   Cutoff time: 2025-10-27 14:30:00
   Max age: 24 hours
   Dry run: False
   Directories: temp, pdfs

📁 Scanning temp/
   ✅ Deleted: test_measure_sheet_1005_20250818_174652.pdf (age: 1704.2h)
   ✅ Deleted: final_measure_sheet_1000_20251012_152722.pdf (age: 408.5h)

📊 Cleanup Summary
   Total PDFs scanned:  45
   PDFs deleted:        42
   PDFs kept:           3
   Errors:              0
```

### Check Current PDF Count
```bash
# Windows
cd temp && dir *.pdf /b | find /c /v ""

# Linux/Mac
ls temp/*.pdf | wc -l
```

---

## Troubleshooting

### PDFs Not Being Deleted After Download?
- Check FastAPI logs for background task execution
- Verify `BackgroundTasks` is imported in `main.py`
- Check file permissions on `temp/` folder

### Daily Cleanup Not Running?
- Check Task Scheduler history
- Verify script path is correct
- Test manually: `python cleanup_old_pdfs.py --dry-run`
- Check Windows Event Viewer for errors

### Too Many PDFs Accumulating?
- Reduce cleanup interval: `--hours 1` (more aggressive)
- Check if cleanup pattern bug is fixed (should be: `{pdf_type}_measure_sheet_{id}_*.pdf`)
- Verify old PDF cleanup is running during PDF generation

---

## Production Deployment

### Do NOT Deploy These Files to Production:
- `tests/` folder
- `test_*.py` files
- `test_*.html` files
- `*.md` documentation (optional)

### DO Deploy:
- `cleanup_old_pdfs.py` (for scheduled cleanup)
- `run_cleanup.bat` (for Windows servers)
- Core application files
- `temp/` folder (empty, but directory needed)

---

## Storage Considerations

### Current Approach (On-Demand Generation)
✅ **Pros:**
- No storage costs
- Always up-to-date with database
- Simple backup strategy (just database)
- No versioning complexity

❌ **Cons:**
- Slight CPU overhead (negligible)
- Requires database access to view PDFs

### Alternative: Permanent Storage
If you need to keep PDFs permanently (legal/audit requirements):

1. Add columns to database:
   ```sql
   ALTER TABLE measure_sheets
   ADD COLUMN initial_pdf_path VARCHAR(255),
   ADD COLUMN final_pdf_path VARCHAR(255);
   ```

2. Store PDFs in permanent folder:
   ```python
   # Move from temp/ to pdfs/
   permanent_path = f"pdfs/{filename}"
   shutil.move(temp_path, permanent_path)
   ```

3. Update database with path:
   ```python
   db.update_measure_sheet(id, {'final_pdf_path': permanent_path})
   ```

**Only use if required by law or company policy.**

---

## Summary

Your cleanup strategy is now:
1. ✅ **Per-measure cleanup**: Deletes old versions when generating new PDF
2. ✅ **Post-download cleanup**: Deletes PDF 5 seconds after download
3. ✅ **Daily cleanup**: Safety net for orphaned PDFs (24 hours)
4. ✅ **Bug fixed**: Cleanup pattern now matches actual filenames
5. ✅ **Test cleanup**: 94 old test PDFs removed

**Result**: `temp/` folder stays clean automatically!
