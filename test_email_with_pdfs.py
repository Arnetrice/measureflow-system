"""Test script to send emails with actual PDF attachments for P-11111"""
from src.core.email.notification_service import EmailNotificationService
from src.core.pdf.measure_sheet_pdf import MeasureSheetPDF
from src.core.database.measure_sheet_db import MeasureSheetDB
from src.core.controllers.search_controller import SearchController
import os
from datetime import datetime

# Override the admin/supervisor emails for testing
os.environ['ADMIN_EMAIL'] = 'arnetricesmith@gmail.com'
os.environ['SUPERVISOR_EMAILS'] = ''  # Only send to test email

email_service = EmailNotificationService()
pdf_service = MeasureSheetPDF()
db = MeasureSheetDB()
search_controller = SearchController()

print("Generating PDFs and sending test emails for P-11111...")
print("="*60)

measure_id = "P-11111"

# Get measure sheet data
measure_sheet = db.get_measure_sheet_by_id(measure_id)
if not measure_sheet:
    print(f"ERROR: Could not find measure sheet {measure_id}")
    exit(1)

print(f"\nFound measure sheet: {measure_sheet.get('customer_name')}")

# ============================================================================
# SCENARIO 1: Initial Measure Sheet with PDF
# ============================================================================
print("\n" + "="*60)
print("SCENARIO 1: Initial Measure Sheet Created")
print("="*60)

# Generate Initial PDF
print("\nGenerating Initial Measure PDF...")
try:
    initial_pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_id, "temp")
    if initial_pdf_path and os.path.exists(initial_pdf_path):
        print(f"SUCCESS - PDF generated: {initial_pdf_path}")
        pdf_size = os.path.getsize(initial_pdf_path) / 1024  # KB
        print(f"PDF size: {pdf_size:.1f} KB")
    else:
        print("FAILED - PDF generation returned None or file doesn't exist")
        initial_pdf_path = None
except Exception as e:
    print(f"ERROR generating PDF: {e}")
    initial_pdf_path = None

# Send Initial Measure email with PDF
print("\nSending Initial Measure email with PDF attachment...")
initial_success = email_service.send_initial_measure_sheet_notification(
    measure_sheet_id=measure_id,
    customer_name=measure_sheet.get('customer_name', 'Unknown'),
    created_by=measure_sheet.get('created_by', 'Unknown'),
    pdf_path=initial_pdf_path
)

if initial_success:
    print("SUCCESS - Initial measure email sent with PDF attachment!")
else:
    print("FAILED - Failed to send initial measure email")

# ============================================================================
# SCENARIO 3: Final Measurements with PDF
# ============================================================================
print("\n" + "="*60)
print("SCENARIO 3: Final Measurements Submitted")
print("="*60)

# Generate Final PDF
print("\nGenerating Final Measure PDF...")
try:
    # Get line items for the measure sheet using the service
    from src.core.services.measure_sheet_search_service import MeasureSheetSearchService
    search_service = MeasureSheetSearchService()
    line_items_result = search_service.get_all_line_items(measure_id)

    if not line_items_result.get('success'):
        print(f"ERROR: Could not get line items: {line_items_result.get('error')}")
        final_pdf_path = None
    else:
        line_items = line_items_result.get('line_items', [])
        print(f"Found {len(line_items)} line items")

        # Prepare PDF data
        pdf_data = {
            'measure_sheet_id': measure_id,
            'customer_name': measure_sheet.get('customer_name'),
            'address': measure_sheet.get('address'),
            'lines': line_items,
            'final_notes': measure_sheet.get('final_notes', '')
        }

        # Generate PDF
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        final_pdf_filename = f"final_measure_sheet_{measure_id}_{timestamp}.pdf"
        final_pdf_path = f"temp/{final_pdf_filename}"

        success = pdf_service.generate_measure_sheet_pdf(pdf_data, final_pdf_path)

        if success and os.path.exists(final_pdf_path):
            print(f"SUCCESS - PDF generated: {final_pdf_path}")
            pdf_size = os.path.getsize(final_pdf_path) / 1024  # KB
            print(f"PDF size: {pdf_size:.1f} KB")
        else:
            print("FAILED - PDF generation failed or file doesn't exist")
            final_pdf_path = None

except Exception as e:
    print(f"ERROR generating PDF: {e}")
    import traceback
    traceback.print_exc()
    final_pdf_path = None

# Prepare measure sheet data for email
measure_sheet_data = {
    'measure_sheet_id': measure_id,
    'customer_name': measure_sheet.get('customer_name', 'Unknown'),
    'address': measure_sheet.get('address', 'N/A'),
    'lines': line_items if final_pdf_path else []
}

# Send Final Measure email with PDF
print("\nSending Final Measure email with PDF attachment...")
final_success = email_service.send_final_measure_notification(
    measure_sheet_data=measure_sheet_data,
    submitted_by="Test User",
    pdf_path=final_pdf_path
)

if final_success:
    print("SUCCESS - Final measure email sent with PDF attachment!")
else:
    print("FAILED - Failed to send final measure email")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "="*60)
print("TEST COMPLETE")
print("="*60)
print(f"\nInitial Email: {'SENT' if initial_success else 'FAILED'}")
print(f"Initial PDF: {'ATTACHED' if initial_pdf_path else 'NOT ATTACHED'}")
print(f"\nFinal Email: {'SENT' if final_success else 'FAILED'}")
print(f"Final PDF: {'ATTACHED' if final_pdf_path else 'NOT ATTACHED'}")
print(f"\nCheck your inbox at arnetricesmith@gmail.com")
print("="*60)
