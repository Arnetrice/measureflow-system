#!/usr/bin/env python3
"""
Script to send Railway app links via email
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

def send_railway_links_email():
    """Send Railway app links via email"""
    
    # Email configuration
    sender_email = os.getenv("SMTP_USERNAME", "arnetricesmith@gmail.com")
    sender_password = os.getenv("SMTP_PASSWORD", "lwme efaj qnyj kvjw")
    receiver_email = "arnetricesmith@gmail.com"
    
    # Railway app URL
    railway_url = "https://sth-erp-production.up.railway.app"
    
    # Email content
    subject = "STH ERP Railway App Links"
    
    body = f"""
    Hello!

    Your STH ERP application is now live on Railway! 🚀

    📱 **Main App URL:**
    {railway_url}

    📋 **Available Pages:**

    1. **Initial Measure Sheet** (Landing Page)
       {railway_url}/measure-sheet/new
       
    2. **Final Measure Interface** (For Installers)
       {railway_url}/final-measure
       
    3. **Dashboard Slideshow**
       {railway_url}/dashboard-slideshow

    📱 **Mobile Access:**
    You can access all these pages on your phone's browser!

    **Features:**
    ✅ MySQL database integration
    ✅ Responsive design for mobile/tablet
    ✅ Email notifications
    ✅ PDF generation
    ✅ Real-time data updates

    Enjoy using your STH ERP system!

    Best regards,
    STH ERP Team
    """
    
    # Create message
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = subject
    
    # Add body to email
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        # Create SMTP session
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        
        # Login to the server
        server.login(sender_email, sender_password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(sender_email, receiver_email, text)
        server.quit()
        
        print("✅ Email sent successfully!")
        print(f"📧 Sent to: {receiver_email}")
        print(f"📱 Railway URL: {railway_url}")
        
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        print("You can manually copy these links:")
        print(f"Main: {railway_url}")
        print(f"Initial Measure: {railway_url}/measure-sheet/new")
        print(f"Final Measure: {railway_url}/final-measure")

if __name__ == "__main__":
    send_railway_links_email() 