#!/usr/bin/env python3
"""
Email Notification Service for Final Measure Interface
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime
from typing import List, Dict, Optional
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class EmailNotificationService:
    """Service for sending email notifications with PDF attachments"""
    
    def __init__(self):
        # Email configuration - these would come from environment variables
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_username = os.getenv('SMTP_USERNAME', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        # Use the same email as the SMTP username to avoid authentication issues
        self.from_email = os.getenv('FROM_EMAIL', self.smtp_username)
        
        # Recipient configuration
        self.admin_email = os.getenv('ADMIN_EMAIL', 'admin@sthwindows.com')
        supervisor_emails_str = os.getenv('SUPERVISOR_EMAILS', 'supervisor@sthwindows.com')
        self.supervisor_emails = [email.strip() for email in supervisor_emails_str.split(',')]
        
    def send_final_measure_notification(self, 
                                      measure_sheet_data: Dict,
                                      submitted_by: str = "Installer",
                                      pdf_path: Optional[str] = None) -> bool:
        """
        Send email notification when final measurements are submitted
        
        Args:
            measure_sheet_data: Complete measure sheet data
            submitted_by: Name of person who submitted
            pdf_path: Path to PDF attachment (optional)
        """
        try:
            
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            project_number = measure_sheet_data.get('project_number', 'N/A')
            display_id = project_number.replace('P-', 'M-') if project_number != 'N/A' else 'N/A'
            msg['Subject'] = f"Final Measurements Submitted - {measure_sheet_data.get('customer_name', 'Unknown')} - Project {display_id}"
            
            # Set recipients
            recipients = [self.admin_email] + self.supervisor_emails
            msg['To'] = ', '.join(recipients)
            
            
            # Create email body
            body = self._create_email_body(measure_sheet_data, submitted_by)
            msg.attach(MIMEText(body, 'html'))
            
            # Attach PDF if provided
            if pdf_path and os.path.exists(pdf_path):
                self._attach_pdf(msg, pdf_path)
            else:
                pass  # No PDF to attach

            # Send email
            if self.smtp_username and self.smtp_password:
                # Real email sending
                with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30) as server:
                    server.starttls()
                    server.login(self.smtp_username, self.smtp_password)
                    server.send_message(msg)
            else:
                # Development mode - just print the email
                print(f"\n{'='*50}")
                print(f"EMAIL NOTIFICATION SENT TO: {', '.join(recipients)}")
                print(f"SUBJECT: {msg['Subject']}")
                print(f"CONTENT:")
                print(body)
                print(f"{'='*50}\n")
            
            logger.info(f"Email notification sent for measure sheet {measure_sheet_data.get('measure_sheet_id')}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {str(e)}")
            return False

    def send_initial_measure_sheet_notification(self, measure_sheet_id: str, customer_name: str, created_by: str, project_number: str, pdf_path: Optional[str] = None) -> bool:
        """
        Send email notification when initial measure sheet is created

        Args:
            measure_sheet_id: ID of the measure sheet
            customer_name: Name of the customer
            created_by: Name of person who created the sheet
            project_number: Project number (e.g., P-12345)
            pdf_path: Path to PDF attachment (optional)
        """
        try:
            
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            display_id = project_number.replace('P-', 'M-')
            msg['Subject'] = f"New Initial Measure Sheet Created - Project {display_id}"
            
            # Set recipients
            recipients = [self.admin_email] + self.supervisor_emails
            msg['To'] = ', '.join(recipients)
            

            # Create email body
            body = self._create_initial_measure_email_body(project_number, customer_name, created_by)
            msg.attach(MIMEText(body, 'html'))
            
            # Attach PDF if provided
            if pdf_path and os.path.exists(pdf_path):
                self._attach_pdf(msg, pdf_path)
            else:
                pass  # No PDF to attach

            # Send email
            if self.smtp_username and self.smtp_password:
                # Real email sending
                with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30) as server:
                    server.starttls()
                    server.login(self.smtp_username, self.smtp_password)
                    server.send_message(msg)
            else:
                # Development mode - just print the email
                print(f"\n{'='*50}")
                print(f"INITIAL MEASURE SHEET EMAIL NOTIFICATION SENT TO: {', '.join(recipients)}")
                print(f"SUBJECT: {msg['Subject']}")
                print(f"CONTENT:")
                print(body)
                print(f"{'='*50}\n")
            
            logger.info(f"Initial measure sheet email notification sent for measure sheet {measure_sheet_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send initial measure sheet email notification: {str(e)}")
            return False
    
    def _create_email_body(self, measure_sheet_data: Dict, submitted_by: str) -> str:
        """Create HTML email body matching PDF styling"""

        # Count line items
        lines = measure_sheet_data.get('lines', [])
        total_count = len(lines)

        # Get address
        address = measure_sheet_data.get('address', 'N/A')

        html_body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Helvetica, Arial, sans-serif; margin: 0; padding: 20px; color: #2D3748; }}
                .header {{ background-color: #4A5568; color: white; padding: 20px; text-align: center; margin-bottom: 20px; }}
                .header h1 {{ margin: 0; font-size: 24px; }}
                .header p {{ margin: 5px 0 0 0; font-size: 14px; }}
                .content {{ margin: 20px 0; }}
                .summary {{ background-color: #F7FAFC; padding: 15px; border-left: 4px solid #4A5568; margin: 15px 0; }}
                .summary p {{ margin: 8px 0; line-height: 1.6; }}
                .footer {{ margin-top: 30px; padding: 15px; background-color: #F7FAFC; border-top: 2px solid #4A5568; }}
                .footer ul {{ margin: 10px 0; padding-left: 20px; }}
                .footer li {{ margin: 5px 0; }}
                strong {{ color: #2D3748; }}
                .attachment-note {{ background-color: #EDF2F7; padding: 12px; border-radius: 4px; margin: 15px 0; font-style: italic; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Final Measurements Submitted</h1>
                <p>STH Windows & Doors</p>
            </div>

            <div class="content">
                <div class="summary">
                    <p><strong>Customer:</strong> {measure_sheet_data.get('customer_name', 'N/A')}</p>
                    <p><strong>Measure Sheet:</strong> {measure_sheet_data.get('project_number', 'N/A').replace('P-', 'M-')}</p>
                    <p><strong>Address:</strong> {address}</p>
                    <p><strong>Submitted By:</strong> {submitted_by}</p>
                    <p><strong>Submission Date:</strong> {datetime.now().strftime('%Y-%m-%d %I:%M %p')}</p>
                    <p><strong>Total Line Items:</strong> {total_count}</p>
                </div>

                <div class="attachment-note">
                    <strong>📎 Attachment:</strong> Complete final measurements, specifications, and project details are included in the attached PDF.
                </div>
            </div>

            <div class="footer">
                <p><strong>Next Steps:</strong></p>
                <ul>
                    <li>Review final measurements for accuracy</li>
                    <li>Approve for production</li>
                    <li>Schedule installation</li>
                </ul>
                <p style="margin-top: 15px; font-size: 12px; color: #718096;"><em>This is an automated notification from the STH Windows Measure Sheet System.</em></p>
            </div>
        </body>
        </html>
        """

        return html_body

    def _create_initial_measure_email_body(self, project_number: str, customer_name: str, created_by: str) -> str:
        """Create HTML email body for initial measure sheet notification matching PDF styling"""

        display_id = project_number.replace('P-', 'M-')
        html_body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Helvetica, Arial, sans-serif; margin: 0; padding: 20px; color: #2D3748; }}
                .header {{ background-color: #4A5568; color: white; padding: 20px; text-align: center; margin-bottom: 20px; }}
                .header h1 {{ margin: 0; font-size: 24px; }}
                .header p {{ margin: 5px 0 0 0; font-size: 14px; }}
                .content {{ margin: 20px 0; }}
                .summary {{ background-color: #F7FAFC; padding: 15px; border-left: 4px solid #4A5568; margin: 15px 0; }}
                .summary p {{ margin: 8px 0; line-height: 1.6; }}
                .footer {{ margin-top: 30px; padding: 15px; background-color: #F7FAFC; border-top: 2px solid #4A5568; }}
                .footer ul {{ margin: 10px 0; padding-left: 20px; }}
                .footer li {{ margin: 5px 0; }}
                strong {{ color: #2D3748; }}
                .attachment-note {{ background-color: #EDF2F7; padding: 12px; border-radius: 4px; margin: 15px 0; font-style: italic; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>New Initial Measure Sheet Created</h1>
                <p>STH Windows & Doors</p>
            </div>

            <div class="content">
                <div class="summary">
                    <p><strong>Measure Sheet:</strong> {display_id}</p>
                    <p><strong>Customer:</strong> {customer_name}</p>
                    <p><strong>Created By:</strong> {created_by}</p>
                    <p><strong>Creation Date:</strong> {datetime.now().strftime('%Y-%m-%d %I:%M %p')}</p>
                </div>

                <div class="attachment-note">
                    <strong>📎 Attachment:</strong> Complete initial measurements, customer information, and project specifications are included in the attached PDF.
                </div>
            </div>

            <div class="footer">
                <p><strong>Next Steps:</strong></p>
                <ul>
                    <li>Review the attached initial measurements</li>
                    <li>Verify customer information and specifications</li>
                    <li>Schedule installer for final measurements</li>
                    <li>Prepare for field visit</li>
                </ul>
                <p style="margin-top: 15px; font-size: 12px; color: #718096;"><em>This is an automated notification from the STH Windows Measure Sheet System.</em></p>
            </div>
        </body>
        </html>
        """

        return html_body
    
    def _attach_pdf(self, msg: MIMEMultipart, pdf_path: str):
        """Attach PDF file to email"""
        try:
            
            with open(pdf_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            filename = os.path.basename(pdf_path)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {filename}'
            )
            msg.attach(part)
            
        except Exception as e:
            logger.error(f"Failed to attach PDF: {str(e)}")

def test_email_service():
    """Test the email notification service"""
    service = EmailNotificationService()
    
    # Sample measure sheet data
    sample_data = {
        'measure_sheet_id': '1008',
        'customer_name': 'Jonathan Hoffman',
        'address': '123 Main St, Anytown, ST 12345',
        'lines': [
            {
                'room': 'Living Room',
                'window_type': 'Double Hung',
                'final_width': 56.12,
                'final_height': 76.25,
                'final_quantity': 2
            },
            {
                'room': 'Kitchen',
                'window_type': 'Casement',
                'final_width': 36.32,
                'final_height': 41.66,
                'final_quantity': 4
            }
        ]
    }
    
    # Test sending email (without PDF for now)
    success = service.send_final_measure_notification(sample_data, "John Installer")
    
    if success:
        print("✅ Email notification sent successfully!")
    else:
        print("❌ Failed to send email notification")

if __name__ == "__main__":
    test_email_service() 