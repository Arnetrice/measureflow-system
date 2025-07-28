#!/usr/bin/env python3
"""
Test script to send a test email
"""

import os
from dotenv import load_dotenv
from src.core.email.notification_service import EmailNotificationService

# Load environment variables
load_dotenv()

def test_email_send():
    """Test sending an email"""
    print("=== Testing Email Send ===")
    
    try:
        email_service = EmailNotificationService()
        
        # Create test data
        test_data = {
            'measure_sheet_id': 'TEST-001',
            'customer_name': 'Test Customer',
            'customer_address': '123 Test St, Test City, TX 12345',
            'created_at': '2024-01-15',
            'lines': [
                {
                    'room': 'Living Room',
                    'type': 'Double Hung',
                    'width_final': 48.5,
                    'height_final': 72.0,
                    'quantity': 2,
                    'notes': 'Test measurement'
                }
            ]
        }
        
        print("Sending test email...")
        success = email_service.send_final_measure_notification(
            measure_sheet_data=test_data,
            submitted_by="Test Installer"
        )
        
        if success:
            print("✅ Test email sent successfully!")
        else:
            print("❌ Test email failed to send")
            
    except Exception as e:
        print(f"❌ Error sending test email: {e}")

if __name__ == "__main__":
    test_email_send() 