from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse  # 🔹 Added import for HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from fastapi.templating import Jinja2Templates
# from slides import router as slides_router
# from orders import router as orders_router
import sys
import os
from datetime import datetime

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.email.notification_service import EmailNotificationService
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

app = FastAPI()

# Serve Static Files (CSS, JS, etc.)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates directory
TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Initialize database connection
db = MeasureSheetDB()

# Initialize email and PDF services
email_service = EmailNotificationService()
pdf_service = MeasureSheetPDF()

# Track recent submissions to prevent duplicate PDF generation
recent_submissions = {}

# Register routes from separate files
# app.include_router(slides_router)
# app.include_router(orders_router)

# Route for home page - redirect to initial measure interface
@app.get("/", response_class=HTMLResponse)
async def serve_home():
    # Redirect to the initial measure interface
    return HTMLResponse(
        content="""
        <!DOCTYPE html>
        <html>
        <head>
            <meta http-equiv="refresh" content="0; url=/measure-sheet/new">
            <title>Redirecting to Initial Measure Interface</title>
        </head>
        <body>
            <p>Redirecting to Initial Measure Interface...</p>
            <p>If you are not redirected automatically, <a href="/measure-sheet/new">click here</a>.</p>
        </body>
        </html>
        """
    )
    
# Route for slide show
@app.get("/dashboard-slideshow", response_class=HTMLResponse)
async def serve_dashboard_slideshow():
    slideshow_path = TEMPLATES_DIR / "dashboard_slide_show.html"
    if slideshow_path.exists():
        with open(slideshow_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Dashboard slideshow page not found"}, status_code=404)

# Route for Final Measure Interface
@app.get("/final-measure", response_class=HTMLResponse)
async def serve_final_measure():
    final_measure_path = TEMPLATES_DIR / "final_measure_interface.html"
    if final_measure_path.exists():
        with open(final_measure_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Final Measure Interface page not found"}, status_code=404)

# Route for Initial Measure Interface
@app.get("/measure-sheet/new", response_class=HTMLResponse)
async def serve_initial_measure():
    initial_measure_path = TEMPLATES_DIR / "initial_measure_interface.html"
    if initial_measure_path.exists():
        with open(initial_measure_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Initial Measure Interface page not found"}, status_code=404)

# API Endpoints for Measure Sheet Data
@app.get("/api/measure-sheets")
async def get_measure_sheets():
    """Get all measure sheets"""
    try:
        measure_sheets = db.get_all_measure_sheets()
        return {"success": True, "data": measure_sheets}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/measure-sheet/{measure_id}")
async def get_measure_sheet(measure_id: str):
    """Get specific measure sheet by ID"""
    try:
        measure_sheet = db.get_measure_sheet_by_id(measure_id)
        if measure_sheet:
            return {"success": True, "data": measure_sheet}
        else:
            return {"success": False, "error": "Measure sheet not found"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/measure-sheet/{measure_id}/update-line/{line_id}")
async def update_measure_line(measure_id: str, line_id: int, data: dict):
    """Update final measurements for a specific line"""
    try:
        success = db.update_final_measurements(
            measure_id=measure_id,
            line_id=line_id,
            final_width=data.get("final_width"),
            final_height=data.get("final_height"),
            final_quantity=data.get("final_quantity"),
            final_notes=data.get("final_notes", "")
        )
        if success:
            return {"success": True, "message": "Measurements updated successfully"}
        else:
            return {"success": False, "error": "Failed to update measurements"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/database-stats")
async def get_database_stats():
    """Get database statistics"""
    try:
        stats = db.get_database_stats()
        return {"success": True, "data": stats}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/measure-sheet/{measure_id}/submit-final")
async def submit_final_measurements(measure_id: str, data: dict):
    """Submit final measurements with email notification and PDF generation"""
    try:
        print(f"🔄 SUBMIT-FINAL ENDPOINT CALLED for measure_id: {measure_id}")
        print(f"📊 Request data: {data}")
        
        # Check for duplicate submission
        submission_key = f"{measure_id}_{datetime.now().strftime('%Y%m%d_%H%M')}"
        if submission_key in recent_submissions:
            print(f"⚠️ Duplicate submission detected for {measure_id}, skipping PDF generation")
            return {
                "success": True, 
                "message": "Submission already processed",
                "email_sent": True,
                "pdf_generated": True
            }
        
        # Track this submission
        recent_submissions[submission_key] = datetime.now()
        
        # Clean up old entries (older than 5 minutes)
        current_time = datetime.now()
        # Remove old entries (older than 5 minutes)
        keys_to_remove = [k for k, v in recent_submissions.items() 
                         if (current_time - v).total_seconds() >= 300]
        for key in keys_to_remove:
            del recent_submissions[key]
        
        # Get the complete measure sheet data
        measure_sheet = db.get_measure_sheet_by_id(measure_id)
        if not measure_sheet:
            return {"success": False, "error": "Measure sheet not found"}
        
        # Update all lines with final measurements
        submitted_by = data.get("submitted_by", "Installer")
        measurements = data.get("measurements", [])
        
        success_count = 0
        for measurement in measurements:
            success = db.update_final_measurements(
                measure_id=measure_id,
                line_id=measurement["line_id"],
                final_width=measurement.get("final_width"),
                final_height=measurement.get("final_height"),
                final_quantity=measurement.get("final_quantity"),
                final_notes=measurement.get("final_notes", "")
            )
            if success:
                success_count += 1
        
        if success_count > 0:
            print(f"✅ Successfully updated {success_count} measurements")
            
            # Re-fetch the measure sheet data AFTER saving final measurements
            updated_measure_sheet = db.get_measure_sheet_by_id(measure_id)
            print(f"🔄 Re-fetched measure sheet data")
            
            # Generate PDF
            pdf_filename = f"measure_sheet_{measure_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            pdf_path = f"temp/{pdf_filename}"
            print(f"📄 Generating PDF: {pdf_path}")
            
            # Ensure temp directory exists
            os.makedirs("temp", exist_ok=True)
            
            try:
                pdf_success = pdf_service.generate_measure_sheet_pdf(updated_measure_sheet, pdf_path)
                print(f"📄 PDF generation result: {pdf_success}")
            except Exception as e:
                print(f"PDF generation error: {e}")
                pdf_success = False
            
            # Send email notification (don't block the response)
            email_success = False
            try:
                email_success = email_service.send_final_measure_notification(
                    measure_sheet_data=updated_measure_sheet,
                    submitted_by=submitted_by,
                    pdf_path=pdf_path if pdf_success else None
                )
            except Exception as e:
                print(f"Email sending error: {e}")
                email_success = False
            
            # Clean up PDF file
            if os.path.exists(pdf_path):
                try:
                    os.remove(pdf_path)
                except:
                    pass
            
            return {
                "success": True, 
                "message": f"Updated {success_count} measurements successfully",
                "email_sent": email_success,
                "pdf_generated": pdf_success
            }
        else:
            return {"success": False, "error": "No measurements were updated"}
            
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/measure-sheet/create")
async def create_initial_measure_sheet(payload: dict):
    """Create a new initial measure sheet with all components"""
    try:
        result = db.create_initial_measure_sheet(payload)
        
        if result.get("success"):
            measure_sheet_id = result.get("measure_sheet_id")
            
            # Generate PDF
            pdf_success = False
            pdf_path = None
            try:
                pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_sheet_id)
                print(f"PDF generated: {pdf_path}")
                if pdf_path and os.path.exists(pdf_path):
                    print(f"✅ PDF path exists: {os.path.exists(pdf_path)}")
                    print(f"📏 PDF file size: {os.path.getsize(pdf_path) if os.path.exists(pdf_path) else 'N/A'} bytes")
                    pdf_success = True
                else:
                    print(f"❌ PDF path is None or file doesn't exist")
            except Exception as e:
                print(f"Error generating PDF: {e}")
                pdf_path = None
            
            # Send email notification
            try:
                print(f"📧 Sending email with PDF path: {pdf_path}")
                email_service.send_initial_measure_sheet_notification(
                    measure_sheet_id=measure_sheet_id,
                    customer_name=f"{payload['customer_info']['first_name']} {payload['customer_info']['last_name']}",
                    created_by=payload['sheet_metadata']['created_by'],
                    pdf_path=pdf_path if pdf_success else None
                )
                print("Email notification sent successfully")
            except Exception as e:
                print(f"Error sending email: {e}")
        
        return result
    except Exception as e:
        print(f"Error creating initial measure sheet: {e}")
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to create initial measure sheet"
        }

# Database Configuration
# Database settings are now handled by environment variables in the database modules
# MYSQLUSER, MYSQLPASSWORD, MYSQLHOST, MYSQLPORT, MYSQLDATABASE are loaded from .env file

# Application Settings
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

