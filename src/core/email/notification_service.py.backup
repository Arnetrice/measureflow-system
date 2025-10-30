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
            print(f"📧 Starting email notification for measure sheet {measure_sheet_data.get('measure_sheet_id')}")
            print(f"📧 SMTP Settings: server={self.smtp_server}, port={self.smtp_port}")
            print(f"📧 From email: {self.from_email}")
            print(f"📧 Admin email: {self.admin_email}")
            print(f"📧 Supervisor emails: {self.supervisor_emails}")
            
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['Subject'] = f"Final Measurements Submitted - {measure_sheet_data.get('customer_name', 'Unknown')} - ID: {measure_sheet_data.get('measure_sheet_id', 'N/A')}"
            
            # Set recipients
            recipients = [self.admin_email] + self.supervisor_emails
            msg['To'] = ', '.join(recipients)
            
            print(f"📧 Recipients: {recipients}")
            
            # Create email body
            body = self._create_email_body(measure_sheet_data, submitted_by)
            msg.attach(MIMEText(body, 'html'))
            
            # Attach PDF if provided
            if pdf_path and os.path.exists(pdf_path):
                print(f"📧 Attaching PDF: {pdf_path}")
                self._attach_pdf(msg, pdf_path)
            else:
                print(f"📧 No PDF to attach: {pdf_path}")
            
            # Send email
            if self.smtp_username and self.smtp_password:
                print(f"📧 Attempting to send email via SMTP...")
                # Real email sending
                with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30) as server:
                    print(f"📧 Connected to SMTP server")
                    server.starttls()
                    print(f"📧 TLS started")
                    server.login(self.smtp_username, self.smtp_password)
                    print(f"📧 Login successful")
                    server.send_message(msg)
                    print(f"📧 Message sent successfully")
                print(f"✅ Email notification sent to {', '.join(recipients)}")
            else:
                print(f"⚠️ SMTP credentials missing - running in development mode")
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
            print(f"❌ Email sending failed: {str(e)}")
            logger.error(f"Failed to send email notification: {str(e)}")
            return False

    def send_initial_measure_sheet_notification(self, measure_sheet_id: str, customer_name: str, created_by: str, pdf_path: Optional[str] = None) -> bool:
        """
        Send email notification when initial measure sheet is created
        
        Args:
            measure_sheet_id: ID of the measure sheet
            customer_name: Name of the customer
            created_by: Name of person who created the sheet
            pdf_path: Path to PDF attachment (optional)
        """
        try:
            print(f"📧 Starting initial measure sheet email notification for {measure_sheet_id}")
            print(f"📧 Customer: {customer_name}, Created by: {created_by}")
            print(f"📧 SMTP Settings: server={self.smtp_server}, port={self.smtp_port}")
            print(f"📧 From email: {self.from_email}")
            print(f"📧 Admin email: {self.admin_email}")
            print(f"📧 Supervisor emails: {self.supervisor_emails}")
            
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['Subject'] = f"New Initial Measure Sheet Created - Job #{measure_sheet_id}"
            
            # Set recipients
            recipients = [self.admin_email] + self.supervisor_emails
            msg['To'] = ', '.join(recipients)
            
            print(f"📧 Recipients: {recipients}")
            
            # Create email body
            body = self._create_initial_measure_email_body(measure_sheet_id, customer_name, created_by)
            msg.attach(MIMEText(body, 'html'))
            
            # Attach PDF if provided
            if pdf_path and os.path.exists(pdf_path):
                print(f"📧 Attaching PDF: {pdf_path}")
                self._attach_pdf(msg, pdf_path)
            else:
                print(f"📧 No PDF to attach: {pdf_path}")
            
            # Send email
            if self.smtp_username and self.smtp_password:
                print(f"📧 Attempting to send initial measure sheet email via SMTP...")
                # Real email sending
                with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30) as server:
                    print(f"📧 Connected to SMTP server")
                    server.starttls()
                    print(f"📧 TLS started")
                    server.login(self.smtp_username, self.smtp_password)
                    print(f"📧 Login successful")
                    server.send_message(msg)
                    print(f"📧 Message sent successfully")
                print(f"✅ Initial measure sheet email notification sent to {', '.join(recipients)}")
            else:
                print(f"⚠️ SMTP credentials missing - running in development mode")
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
            print(f"❌ Initial measure sheet email sending failed: {str(e)}")
            logger.error(f"Failed to send initial measure sheet email notification: {str(e)}")
            return False
    
    def _create_email_body(self, measure_sheet_data: Dict, submitted_by: str) -> str:
        """Create HTML email body"""
        
        # Count completed measurements
        lines = measure_sheet_data.get('lines', [])
        completed_count = sum(1 for line in lines if line.get('final_width') and line.get('final_height'))
        total_count = len(lines)
        
        # Create measurement summary
        measurement_summary = ""
        for line in lines:
            if line.get('final_width') and line.get('final_height'):
                measurement_summary += f"""
                <tr>
                    <td>{line.get('room', 'N/A')}</td>
                    <td>{line.get('window_type', 'N/A')}</td>
                    <td>{line.get('final_width', 'N/A')}"</td>
                    <td>{line.get('final_height', 'N/A')}"</td>
                    <td>{line.get('final_quantity', 'N/A')}</td>
                </tr>
                """
        
        html_body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #B22222; color: white; padding: 20px; text-align: center; }}
                .content {{ margin: 20px 0; }}
                .summary {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; }}
                table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #B22222; color: white; }}
                .footer {{ margin-top: 20px; padding: 15px; background-color: #f8f9fa; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Final Measurements Submitted</h1>
                <p>STH Windows & Doors</p>
            </div>
            
            <div class="content">
                <h2>Project Details</h2>
                <p><strong>Customer:</strong> {measure_sheet_data.get('customer_name', 'N/A')}</p>
                <p><strong>Measure Sheet ID:</strong> {measure_sheet_data.get('measure_sheet_id', 'N/A')}</p>
                <p><strong>Address:</strong> {measure_sheet_data.get('address', 'N/A')}</p>
                <p><strong>Submitted By:</strong> {submitted_by}</p>
                <p><strong>Submission Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                
                <div class="summary">
                    <h3>Summary</h3>
                    <p><strong>Completed Measurements:</strong> {completed_count} of {total_count}</p>
                    <p><strong>Completion Rate:</strong> {(completed_count/total_count*100):.1f}%</p>
                </div>
                
                <h3>Completed Measurements</h3>
                <table>
                    <thead>
                        <tr>
                            <th>Room</th>
                            <th>Type</th>
                            <th>Width</th>
                            <th>Height</th>
                            <th>Quantity</th>
                        </tr>
                    </thead>
                    <tbody>
                        {measurement_summary}
                    </tbody>
                </table>
            </div>
            
            <div class="footer">
                <p><strong>Next Steps:</strong></p>
                <ul>
                    <li>Review final measurements for accuracy</li>
                    <li>Approve for production</li>
                    <li>Schedule installation</li>
                </ul>
                <p><em>This is an automated notification from the STH Windows Final Measure Interface.</em></p>
            </div>
        </body>
        </html>
        """
        
        return html_body

    def _create_initial_measure_email_body(self, measure_sheet_id: str, customer_name: str, created_by: str) -> str:
        """Create HTML email body for initial measure sheet notification"""
        
        html_body = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #B22222; color: white; padding: 20px; text-align: center; }}
                .content {{ margin: 20px 0; }}
                .summary {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; }}
                .footer {{ margin-top: 20px; padding: 15px; background-color: #f8f9fa; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>New Initial Measure Sheet Created</h1>
                <p>STH Windows & Doors</p>
            </div>
            
            <div class="content">
                <h2>Project Details</h2>
                <p><strong>Job ID:</strong> #{measure_sheet_id}</p>
                <p><strong>Customer:</strong> {customer_name}</p>
                <p><strong>Created By:</strong> {created_by}</p>
                <p><strong>Creation Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                
                <div class="summary">
                    <h3>Summary</h3>
                    <p>A new initial measure sheet has been created and is ready for review.</p>
                    <p>The attached PDF contains all customer information, project specifications, and initial measurements.</p>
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
                <p><em>This is an automated notification from the STH Windows Measure Sheet System.</em></p>
            </div>
        </body>
        </html>
        """
        
        return html_body
    
    def _attach_pdf(self, msg: MIMEMultipart, pdf_path: str):
        """Attach PDF file to email"""
        try:
            print(f"📎 Starting PDF attachment process for: {pdf_path}")
            print(f"📏 File size: {os.path.getsize(pdf_path)} bytes")
            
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
            print(f"✅ PDF attached successfully: {filename}")
            
        except Exception as e:
            print(f"❌ Failed to attach PDF: {str(e)}")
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