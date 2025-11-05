"""Test script to send sample emails for both scenarios"""
from src.core.email.notification_service import EmailNotificationService
import os

# Override the admin/supervisor emails for testing
os.environ['ADMIN_EMAIL'] = 'arnetricesmith@gmail.com'
os.environ['SUPERVISOR_EMAILS'] = ''  # Only send to test email

email_service = EmailNotificationService()

print("Sending test emails to arnetricesmith@gmail.com...")
print("="*50)

# Scenario 1: Initial Measure Sheet Created
print("\n1. Sending Initial Measure Sheet notification...")
initial_success = email_service.send_initial_measure_sheet_notification(
    measure_sheet_id="TEST-001",
    customer_name="John & Jane Doe",
    created_by="Test User"
)

if initial_success:
    print("SUCCESS - Initial measure email sent successfully!")
else:
    print("FAILED - Failed to send initial measure email")

print("\n" + "="*50)

# Scenario 3: Final Measurements Submitted
print("\n2. Sending Final Measure notification...")
sample_measure_data = {
    'measure_sheet_id': 'TEST-001',
    'customer_name': 'John & Jane Doe',
    'address': '123 Main Street, Tampa, FL 33601',
    'lines': [
        {'line_id': 1, 'room': 'Living Room', 'product_type': 'Windows'},
        {'line_id': 2, 'room': 'Master Bedroom', 'product_type': 'Windows'},
        {'line_id': 3, 'room': 'Kitchen', 'product_type': 'Sliding Glass Door'},
        {'line_id': 4, 'room': 'Front Entry', 'product_type': 'Swing Door'},
    ]
}

final_success = email_service.send_final_measure_notification(
    measure_sheet_data=sample_measure_data,
    submitted_by="Field Installer"
)

if final_success:
    print("SUCCESS - Final measure email sent successfully!")
else:
    print("FAILED - Failed to send final measure email")

print("\n" + "="*50)
print("\nTest complete! Check your inbox at arnetricesmith@gmail.com")
