"""Find a measure sheet with data and send test emails - using production logic"""
import os
os.environ['ADMIN_EMAIL'] = 'arnetricesmith@gmail.com'
os.environ['SUPERVISOR_EMAILS'] = ''

from src.core.email.notification_service import EmailNotificationService
from src.core.pdf.measure_sheet_pdf import MeasureSheetPDF
from src.core.controllers.search_controller import SearchController
from datetime import datetime

# Use the same services as production
search_controller = SearchController()
email_service = EmailNotificationService()
pdf_service = MeasureSheetPDF()

# Find measure sheets with line items by checking a few recent ones
print("Searching for measure sheets with data...")
print("="*60)

# Use measure_sheet_id = 1 as requested
measure_id = "1"

# Use production logic to get measure sheet data
try:
    result = search_controller.search_for_final_measure_population(measure_id)
    if result.get('success'):
        measure_sheet = result.get('measure_sheet')
        line_items = result.get('line_items', [])
        count = len(line_items)
        print(f"Found measure_sheet_id {measure_id} with {count} line items!")
        if count == 0:
            print("WARNING: No line items found!")
    else:
        print(f"Measure sheet {measure_id} not found or failed to load: {result.get('message')}")
        exit(1)
except Exception as e:
    print(f"Error loading measure sheet {measure_id}: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print(f"\nUsing Measure Sheet: {measure_id}")
print(f"Customer: {measure_sheet.get('customer_first_name')} {measure_sheet.get('customer_last_name')}")
print("="*60)

# ============================================================================
# Generate and send Initial Measure email with PDF
# ============================================================================
print("\n1. Generating Initial Measure PDF...")
initial_pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_id, "temp")

if initial_pdf_path and os.path.exists(initial_pdf_path):
    pdf_size = os.path.getsize(initial_pdf_path) / 1024
    print(f"   PDF generated: {pdf_size:.1f} KB")

    print("   Sending email with PDF...")
    success = email_service.send_initial_measure_sheet_notification(
        measure_sheet_id=measure_id,
        customer_name=f"{measure_sheet.get('customer_first_name')} {measure_sheet.get('customer_last_name')}",
        created_by=measure_sheet.get('created_by', 'Unknown'),
        pdf_path=initial_pdf_path
    )
    print(f"   {'SUCCESS' if success else 'FAILED'}")
else:
    print("   FAILED to generate PDF")

# ============================================================================
# Generate and send Final Measure email with PDF (using production logic)
# ============================================================================
print("\n2. Generating Final Measure PDF...")

# Use the EXACT production logic from main.py lines 1115-1131
pdf_data = {
    'measure_sheet_id': measure_sheet.get('measure_sheet_id'),
    'customer_name': f"{measure_sheet.get('customer_first_name', '')} {measure_sheet.get('customer_last_name', '')}".strip(),
    'project_number': measure_sheet.get('project_number', 'N/A'),
    'full_address': measure_sheet.get('full_address', 'N/A'),
    'customer_email': measure_sheet.get('customer_email', 'N/A'),
    'customer_phone': measure_sheet.get('customer_phone', 'N/A'),
    'created_by': measure_sheet.get('created_by', 'N/A'),
    'manufacturers': measure_sheet.get('manufacturers', []),
    'final_notes': measure_sheet.get('final_notes', ''),
    'status': measure_sheet.get('measure_status', 'Draft'),
    'final_measure_status': measure_sheet.get('final_measure_status', 'Not Started'),
    'lines': line_items  # Already retrieved using production method
}

# Generate PDF
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
final_pdf_path = f"temp/final_measure_sheet_{measure_id}_{timestamp}.pdf"

success = pdf_service.generate_measure_sheet_pdf(pdf_data, final_pdf_path)

if success and os.path.exists(final_pdf_path):
    pdf_size = os.path.getsize(final_pdf_path) / 1024
    print(f"   PDF generated: {pdf_size:.1f} KB")
    print(f"   Line items in PDF: {len(line_items)}")

    print("   Sending email with PDF...")
    email_success = email_service.send_final_measure_notification(
        measure_sheet_data=pdf_data,
        submitted_by="Test User",
        pdf_path=final_pdf_path
    )
    print(f"   {'SUCCESS' if email_success else 'FAILED'}")
else:
    print("   FAILED to generate PDF")

print("\n" + "="*60)
print("Check your inbox at arnetricesmith@gmail.com")
print("="*60)
