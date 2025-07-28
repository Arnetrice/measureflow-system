#!/usr/bin/env python3
"""
Test script for PDF generation and email attachment for initial measure sheets
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.pdf.measure_sheet_pdf import MeasureSheetPDF
from core.email.notification_service import EmailNotificationService

def test_pdf_and_email():
    """Test PDF generation and email attachment"""
    
    try:
        # Initialize services
        db = MeasureSheetDB()
        pdf_service = MeasureSheetPDF()
        email_service = EmailNotificationService()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Get the latest measure sheet (the one we just created)
        measure_sheets = db.get_all_measure_sheets()
        if not measure_sheets:
            print("❌ No measure sheets found!")
            return
        
        # Use the most recent measure sheet
        latest_sheet = measure_sheets[-1]
        measure_sheet_id = latest_sheet['measure_sheet_id']
        print(f"🔍 Testing with measure sheet ID: {measure_sheet_id}")
        
        # Get detailed measure sheet data
        measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
        if not measure_sheet_data:
            print("❌ Could not get measure sheet details!")
            return
        
        print(f"✅ Found measure sheet for: {measure_sheet_data['customer_name']}")
        
        # Test PDF generation
        print("\n📄 Testing PDF generation...")
        pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_sheet_id)
        
        if pdf_path and os.path.exists(pdf_path):
            print(f"✅ PDF generated successfully: {pdf_path}")
            print(f"📏 File size: {os.path.getsize(pdf_path)} bytes")
            
            # Test email with PDF attachment
            print("\n📧 Testing email with PDF attachment...")
            email_success = email_service.send_initial_measure_sheet_notification(
                measure_sheet_id=measure_sheet_id,
                customer_name=measure_sheet_data['customer_name'],
                created_by="Test User",
                pdf_path=pdf_path
            )
            
            if email_success:
                print("✅ Email sent successfully with PDF attachment!")
            else:
                print("❌ Email sending failed!")
            
            # Clean up PDF file
            try:
                os.remove(pdf_path)
                print(f"🧹 Cleaned up PDF file: {pdf_path}")
            except Exception as e:
                print(f"⚠️ Could not clean up PDF file: {e}")
                
        else:
            print("❌ PDF generation failed!")
            print(f"PDF path: {pdf_path}")
            if pdf_path:
                print(f"File exists: {os.path.exists(pdf_path)}")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_pdf_and_email() 