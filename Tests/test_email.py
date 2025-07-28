#!/usr/bin/env python3
"""
Test script to check email service configuration
"""

import os
from dotenv import load_dotenv
from src.core.email.notification_service import EmailNotificationService

# Load environment variables
load_dotenv()

def test_email_config():
    """Test email service configuration"""
    print("=== Email Service Configuration Test ===")
    
    # Check environment variables
    print(f"SMTP_SERVER: {os.getenv('SMTP_SERVER', 'NOT SET')}")
    print(f"SMTP_PORT: {os.getenv('SMTP_PORT', 'NOT SET')}")
    print(f"SMTP_USERNAME: {os.getenv('SMTP_USERNAME', 'NOT SET')}")
    print(f"SMTP_PASSWORD: {'SET' if os.getenv('SMTP_PASSWORD') else 'NOT SET'}")
    print(f"ADMIN_EMAIL: {os.getenv('ADMIN_EMAIL', 'NOT SET')}")
    print(f"SUPERVISOR_EMAILS: {os.getenv('SUPERVISOR_EMAILS', 'NOT SET')}")
    
    # Test email service initialization
    try:
        email_service = EmailNotificationService()
        print(f"\nEmail Service initialized successfully!")
        print(f"Admin email: {email_service.admin_email}")
        print(f"Supervisor emails: {email_service.supervisor_emails}")
        
        # Test if credentials are available
        if email_service.smtp_username and email_service.smtp_password:
            print("✅ Email credentials are configured - will send real emails")
        else:
            print("⚠️  Email credentials not configured - will print emails in development mode")
            
    except Exception as e:
        print(f"❌ Error initializing email service: {e}")

if __name__ == "__main__":
    test_email_config() 