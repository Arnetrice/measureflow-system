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
from typing import List, Dict, Optional, Any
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
        self.admin_email = os.getenv('ADMIN_EMAIL', 'co@sthwindows.com')
        supervisor_emails_str = os.getenv('SUPERVISOR_EMAILS', 'supervisor@sthwindows.com')
        self.supervisor_emails = [
            e.strip() for e in supervisor_emails_str.split(',') if e.strip()
        ]

    @staticmethod
    def _resolve_site_address(measure_sheet_data: Dict[str, Any]) -> str:
        """Job/site address: property-style full_address first, then legacy address key."""
        full = measure_sheet_data.get('full_address')
        if full is not None:
            s = str(full).strip()
            if s and s.lower() not in ('none', 'null'):
                return s
        addr = measure_sheet_data.get('address')
        if addr is not None:
            s = str(addr).strip()
            if s:
                return s
        return 'N/A'

    @staticmethod
    def _count_final_line_items(lines: List[Any]) -> int:
        """Count final openings: Final measure_type rows only when present; else row count."""
        if not lines:
            return 0
        if any(isinstance(line, dict) and 'measure_type' in line for line in lines):
            return sum(
                1
                for line in lines
                if isinstance(line, dict) and line.get('measure_type') == 'Final'
            )
        return len(lines)

    @staticmethod
    def _count_initial_line_items(lines: List[Any]) -> int:
        """Count initial openings: Initial measure_type rows only when present; else row count."""
        if not lines:
            return 0
        if any(isinstance(line, dict) and 'measure_type' in line for line in lines):
            return sum(
                1
                for line in lines
                if isinstance(line, dict) and line.get('measure_type') == 'Initial'
            )
        return len(lines)

    @staticmethod
    def _format_measure_sheet_number(project_number: str) -> str:
        """Display id M-… derived from project P-… when applicable."""
        if not project_number or project_number == 'N/A':
            return 'N/A'
        if project_number.startswith('P-'):
            return 'M-' + project_number[2:]
        return project_number
        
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
            project_number = measure_sheet_data.get('project_number') or 'N/A'
            customer_name = measure_sheet_data.get('customer_name', 'Unknown')
            msg['Subject'] = (
                f"Final Measurements Submitted - {customer_name} - Project {project_number}"
            )
            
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

    def send_initial_measure_sheet_notification(
        self,
        measure_sheet_id: str,
        customer_name: str,
        created_by: str,
        project_number: Optional[str] = None,
        pdf_path: Optional[str] = None,
        measure_sheet_data: Optional[Dict] = None,
    ) -> bool:
        """
        Send email notification when initial measure sheet is created or finalized

        Args:
            measure_sheet_id: ID of the measure sheet
            customer_name: Name of the customer
            created_by: Name of person who created/submitted the sheet
            project_number: Optional project number (e.g.P-12345)
            pdf_path: Path to PDF attachment (optional)
            measure_sheet_data: Full sheet dict for body (lines, version, address);
                if omitted, body uses passed-in fields and defaults.
        """
        try:
            
            # Create email message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            data: Dict[str, Any] = dict(measure_sheet_data) if measure_sheet_data else {}
            data.setdefault('customer_name', customer_name)
            pn = (
                project_number
                or data.get('project_number')
                or str(measure_sheet_id)
            )
            data['project_number'] = pn if pn else 'N/A'
            if data.get('measure_sheet_id') is None:
                data['measure_sheet_id'] = measure_sheet_id
            lines = data.get('lines') or data.get('line_items') or []
            data['lines'] = lines

            cust = data.get('customer_name', customer_name)
            proj = data.get('project_number') or 'N/A'
            msg['Subject'] = f"Initial Measurements Submitted - {cust} - Project {proj}"
            
            # Set recipients
            recipients = [self.admin_email] + self.supervisor_emails
            msg['To'] = ', '.join(recipients)
            

            # Create email body
            body = self._create_initial_measure_email_body(data, created_by)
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

        lines = measure_sheet_data.get('lines') or measure_sheet_data.get('line_items') or []
        total_count = self._count_final_line_items(lines)

        address = self._resolve_site_address(measure_sheet_data)
        project_number = measure_sheet_data.get('project_number') or 'N/A'
        version = measure_sheet_data.get('version')
        version_display = version if version is not None and version != '' else 'N/A'
        measure_sheet_number = self._format_measure_sheet_number(project_number)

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
                    <p><strong>Project:</strong> {project_number}</p>
                    <p><strong>Measure Sheet:</strong> {measure_sheet_number}</p>
                    <p><strong>Version:</strong> {version_display}</p>
                    <p><strong>Property Address:</strong> {address}</p>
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

    def _create_initial_measure_email_body(
        self,
        measure_sheet_data: Dict[str, Any],
        submitted_by: str,
    ) -> str:
        """Body layout aligned with final-measure email; counts Initial lines."""

        lines = measure_sheet_data.get('lines') or measure_sheet_data.get('line_items') or []
        total_count = self._count_initial_line_items(lines)

        address = self._resolve_site_address(measure_sheet_data)
        project_number = measure_sheet_data.get('project_number') or 'N/A'
        version = measure_sheet_data.get('version')
        version_display = version if version is not None and version != '' else 'N/A'
        measure_sheet_number = self._format_measure_sheet_number(project_number)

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
                <h1>Initial Measurements Submitted</h1>
                <p>STH Windows & Doors</p>
            </div>

            <div class="content">
                <div class="summary">
                    <p><strong>Customer:</strong> {measure_sheet_data.get('customer_name', 'N/A')}</p>
                    <p><strong>Project:</strong> {project_number}</p>
                    <p><strong>Measure Sheet:</strong> {measure_sheet_number}</p>
                    <p><strong>Version:</strong> {version_display}</p>
                    <p><strong>Property Address:</strong> {address}</p>
                    <p><strong>Submitted By:</strong> {submitted_by}</p>
                    <p><strong>Submission Date:</strong> {datetime.now().strftime('%Y-%m-%d %I:%M %p')}</p>
                    <p><strong>Total Line Items:</strong> {total_count}</p>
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

    def send_change_order_notification(
        self,
        *,
        customer_name: str,
        measure_sheet_id: int,
        phase: str,
        notes: str,
        submitted_by: str,
        submitted_at: datetime,
        field_changes: Optional[List[Dict[str, str]]] = None,
    ) -> bool:
        """
        Send Change Order notification email.

        Spec:
        - Recipient: only co@sthwindows.com
        - Email content includes customer name, measure sheet ID, phase, notes,
          submitted_by/submitted_at, and optional field old->new changes.
        """
        try:
            recipient = "co@sthwindows.com"

            # Map canonical DB column names to human labels for email.
            field_label_map = {
                "stucco": "Stucco",
                "bucking": "Bucking",
                "trim": "Trim",
                "coil_wrap": "Coil Wrap",
                "sill_replacement": "Sill Replacement",
                "floor_cut_back": "Floor Cut Back",
                "build_out": "Build Out",
                "other": "Other",
            }

            field_changes = field_changes or []
            field_rows_html = ""
            for fc in field_changes:
                field_name = fc.get("field_name") or ""
                old_value = fc.get("old_value")
                new_value = fc.get("new_value")

                if new_value is None and old_value is None:
                    continue

                label = field_label_map.get(field_name, field_name)
                if old_value is not None and str(old_value).strip() != "":
                    field_rows_html += (
                        f"<li><strong>{label}:</strong> {old_value} &#8594; {new_value if new_value is not None else ''}</li>"
                    )
                else:
                    field_rows_html += (
                        f"<li><strong>{label}:</strong> {new_value if new_value is not None else ''}</li>"
                    )

            submitted_at_str = submitted_at.strftime("%Y-%m-%d %I:%M %p")

            msg = MIMEMultipart("alternative")
            msg["From"] = self.from_email
            msg["To"] = recipient
            msg["Subject"] = f"Change Order Submitted - {customer_name} - Measure {measure_sheet_id}"

            body = f"""
            <html>
                <head>
                    <style>
                        body {{ font-family: Helvetica, Arial, sans-serif; margin: 0; padding: 20px; color: #2D3748; }}
                        .header {{ background-color: #4A5568; color: white; padding: 20px; text-align: left; margin-bottom: 20px; }}
                        .content {{ margin: 20px 0; }}
                        .summary {{ background-color: #F7FAFC; padding: 15px; border-left: 4px solid #4A5568; margin: 15px 0; }}
                        .footer {{ margin-top: 20px; padding-top: 15px; border-top: 1px solid #E2E8F0; color: #718096; font-size: 12px; }}
                        ul {{ margin: 10px 0 0 20px; padding: 0; }}
                        li {{ margin: 6px 0; }}
                        .notes {{ white-space: pre-wrap; }}
                    </style>
                </head>
                <body>
                    <div class="header">
                        <h1 style="margin: 0; font-size: 20px;">Change Order Submitted</h1>
                    </div>

                    <div class="content">
                        <div class="summary">
                            <p><strong>Customer:</strong> {customer_name}</p>
                            <p><strong>Measure Sheet ID:</strong> {measure_sheet_id}</p>
                            <p><strong>Phase:</strong> {phase}</p>
                            <p><strong>Submitted By:</strong> {submitted_by}</p>
                            <p><strong>Submitted At:</strong> {submitted_at_str}</p>
                        </div>

                        <div style="background-color:#EDF2F7; padding:12px; border-radius:6px; margin:15px 0;">
                            <p style="margin:0 0 8px 0;"><strong>Notes</strong></p>
                            <div class="notes">{notes}</div>
                        </div>

                        {"<div style=\"margin-top:10px;\"><p style=\"margin:0 0 8px 0;\"><strong>Field Changes</strong></p><ul>" + field_rows_html + "</ul></div>" if field_rows_html else ""}
                    </div>

                    <div class="footer">
                        <em>This is an automated notification from the STH Measure Sheet System.</em>
                    </div>
                </body>
            </html>
            """

            msg.attach(MIMEText(body, "html"))

            if self.smtp_username and self.smtp_password:
                with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=30) as server:
                    server.starttls()
                    server.login(self.smtp_username, self.smtp_password)
                    server.send_message(msg)
            else:
                # Development mode - just print the email
                print(f"\n{'='*50}")
                print(f"CHANGE ORDER EMAIL NOTIFICATION SENT TO: {recipient}")
                print(f"SUBJECT: {msg['Subject']}")
                print(body)
                print(f"{'='*50}\n")

            logger.info(f"Change order email sent for measure sheet {measure_sheet_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to send change order notification: {str(e)}")
            return False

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