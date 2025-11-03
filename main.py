from fastapi import FastAPI, Query, Request, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse  # 🔹 Added import for HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
# from slides import router as slides_router
# from orders import router as orders_router
import sys
import os
import time
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables from .env file (for local development)
load_dotenv()

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.database.customer_db import CustomerDB
from core.database.inventory_db import InventoryDB
from core.email.notification_service import EmailNotificationService
from core.pdf.measure_sheet_pdf import MeasureSheetPDF
from apscheduler.schedulers.background import BackgroundScheduler

# ============================================================================
# AUTOMATED PDF CLEANUP FUNCTION
# ============================================================================

def scheduled_pdf_cleanup():
    """
    Scheduled job to clean up old PDFs
    Runs daily at 2:00 AM
    """
    from cleanup_old_pdfs import cleanup_old_pdfs

    print(f"\n{'='*60}")
    print(f"*** Starting scheduled PDF cleanup - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    try:
        results = cleanup_old_pdfs(
            directories=['temp', 'pdfs'],
            max_age_hours=24,
            dry_run=False
        )

        print(f"\n*** Scheduled cleanup completed successfully")
        print(f"    PDFs deleted: {results['total_deleted']}")
        print(f"    PDFs kept: {results['total_kept']}")
        print(f"    Errors: {results['errors']}")
        print(f"{'='*60}\n")

    except Exception as e:
        print(f"\n*** ERROR: Scheduled cleanup failed: {str(e)}")
        print(f"{'='*60}\n")

# ============================================================================
# SCHEDULER SETUP (Using modern lifespan event handlers)
# ============================================================================

# Scheduler will be initialized in lifespan context
scheduler = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    Replaces deprecated @app.on_event decorators
    """
    global scheduler

    # Startup: Initialize scheduler
    # TEMPORARILY DISABLED: Scheduler disabled to test Railway deployment
    print("\n*** PDF cleanup scheduler DISABLED for Railway testing\n")

    # Uncomment below to enable scheduler
    # try:
    #     print("\n*** Starting PDF cleanup scheduler...")
    #     scheduler = BackgroundScheduler(daemon=True)
    #     scheduler.add_job(
    #         scheduled_pdf_cleanup,
    #         trigger='cron',
    #         hour=2,
    #         minute=0,
    #         id='daily_pdf_cleanup',
    #         name='Daily PDF Cleanup',
    #         replace_existing=True
    #     )
    #     scheduler.start()
    #     print("*** PDF cleanup scheduler started successfully")
    #     print("    -> Daily cleanup scheduled for 2:00 AM")
    #     print("    -> PDFs older than 24 hours will be deleted automatically\n")
    # except Exception as e:
    #     print(f"*** WARNING: Failed to start scheduler: {str(e)}")
    #     print("*** Application will continue without scheduled cleanup\n")

    yield  # Application runs here

    # Shutdown: Clean up scheduler
    if scheduler:
        try:
            print("\n*** Shutting down PDF cleanup scheduler...")
            scheduler.shutdown(wait=False)
            print("*** Scheduler stopped\n")
        except Exception as e:
            print(f"*** WARNING: Error shutting down scheduler: {str(e)}\n")

# ============================================================================
# INITIALIZE FASTAPI APP
# ============================================================================

app = FastAPI(lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global submission lock to prevent rapid duplicate submissions
submission_locks = {}

# Dashboard stats cache to improve performance
dashboard_stats_cache = {
    "data": None,
    "timestamp": None,
    "ttl": 5  # Cache for 5 seconds
}

# Cache control headers to prevent caching
@app.middleware("http")
async def add_cache_control_headers(request: Request, call_next):
    response = await call_next(request)
    
    # Disable caching for all responses
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    
    # Add ETag to force revalidation
    response.headers["ETag"] = f'"{datetime.now().timestamp()}"'
    
    return response

@app.get("/__whoami")
def whoami():
    import os, sys, inspect
    import core.database.measure_sheet_db as msdb
    return {
        "pid": os.getpid(),
        "cwd": os.getcwd(),
        "python": sys.executable,
        "main_file": __file__,
        "measure_sheet_db_file": msdb.__file__,
        "env": {
            "ENVIRONMENT": os.getenv("ENVIRONMENT"),
            "DEBUG": os.getenv("DEBUG"),
        }
    }

# Serve Static Files (CSS, JS, etc.) with cache control
from fastapi.staticfiles import StaticFiles
from fastapi import Response

class NoCacheStaticFiles(StaticFiles):
    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response

app.mount("/static", NoCacheStaticFiles(directory="static"), name="static")

# Setup templates directory
TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Initialize database connections
db = MeasureSheetDB()
customer_db = CustomerDB()
inventory_db = InventoryDB()

# Initialize email and PDF services
email_service = EmailNotificationService()
pdf_service = MeasureSheetPDF()

# Track recent submissions to prevent duplicate PDF generation
recent_submissions = {}

# Register routes from separate files
# app.include_router(slides_router)
# app.include_router(orders_router)

# Window and door defaults are stored in measure_sheets table
# Legacy window_defaults and door_defaults routes removed

# Materials/product_lines routes removed - tables not used
# Material selections use hardcoded values in frontend

# ONE-TIME DATABASE INITIALIZATION ENDPOINT (Remove after use)
@app.get("/init-database-schema")
async def init_database_schema():
    """
    ONE-TIME ENDPOINT: Initialize the database schema
    Visit this URL once to set up the clean database schema on Railway
    REMOVE THIS ENDPOINT AFTER RUNNING IT ONCE
    """
    try:
        from init_railway_db import init_railway_database
        success = init_railway_database()

        if success:
            return JSONResponse({
                "success": True,
                "message": "Database schema initialized successfully!",
                "tables_created": [
                    "customers",
                    "properties",
                    "measure_sheets",
                    "measure_lines",
                    "measure_sheet_status_history"
                ],
                "next_step": "You can now use the application. Remember to remove this endpoint from main.py"
            })
        else:
            return JSONResponse({
                "success": False,
                "message": "Failed to initialize database schema. Check server logs."
            }, status_code=500)

    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e),
            "message": "Error initializing database schema"
        }, status_code=500)

# Route for dashboard page
@app.get("/dashboard", response_class=HTMLResponse)
async def serve_dashboard(request: Request):
    """Serve the dashboard interface"""
    try:
        return templates.TemplateResponse(
            "dashboard.html", 
            {"request": request},
            headers={"Content-Type": "text/html; charset=utf-8"}
        )
    except Exception as e:
        print(f"Error serving dashboard: {e}")
        return HTMLResponse(
            content=f"<html><body><h1>Error loading dashboard</h1><p>{str(e)}</p></body></html>",
            status_code=500
        )

# Route for home page - redirect to initial measure interface

@app.get("/", response_class=HTMLResponse)
async def serve_home():
    # Redirect to the initial measure interface
    return HTMLResponse(
        content="""
        <!DOCTYPE html>
        <html>
        <head>
            <meta http-equiv="refresh" content="0; url=/measure-sheet/initial">
            <title>Redirecting to Initial Measure Interface</title>
        </head>
        <body>
            <p>Redirecting to Initial Measure Interface...</p>
            <p>If you are not redirected automatically, <a href="/measure-sheet/initial">click here</a>.</p>
        </body>
        </html>
        """
    )
    


# Route for PDF Generation Interface
@app.get("/pdf-generation", response_class=HTMLResponse)
async def serve_pdf_generation(request: Request):
    """Serve the PDF generation interface"""
    return templates.TemplateResponse("pdf_generation.html", {"request": request})

# Route for Final Measure Interface (renamed from /final-measure)
@app.get("/measure-sheet/final", response_class=HTMLResponse)
async def serve_final_measure():
    final_measure_path = TEMPLATES_DIR / "final_measure_interface.html"
    if final_measure_path.exists():
        with open(final_measure_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Final Measure Interface page not found"}, status_code=404)

# Route for Initial Measure Interface (renamed from /measure-sheet/new)
@app.get("/measure-sheet/initial", response_class=HTMLResponse)
async def serve_initial_measure():
    initial_measure_path = TEMPLATES_DIR / "initial_measure_interface.html"
    if initial_measure_path.exists():
        with open(initial_measure_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Initial Measure Interface page not found"}, status_code=404)



# Route for Measure Sheet Edit Interface
@app.get("/initial-measure-sheet/edit/{measure_id}", response_class=HTMLResponse)
async def serve_measure_sheet_edit(measure_id: str):
    """Serve the measure sheet edit interface"""
    edit_path = TEMPLATES_DIR / "initial_measure_interface.html"
    if edit_path.exists():
        with open(edit_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Measure Sheet Edit page not found"}, status_code=404)

# Route for Final Measure Sheet Interface
@app.get("/final-measure-sheet", response_class=HTMLResponse)
async def serve_final_measure_sheet():
    """Serve the final measure sheet interface"""
    final_measure_path = TEMPLATES_DIR / "final_measure_interface.html"
    if final_measure_path.exists():
        with open(final_measure_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Final Measure Sheet page not found"}, status_code=404)

# Route for Validation Test Page
@app.get("/test-validation", response_class=HTMLResponse)
async def serve_validation_test():
    test_path = Path("test_form_submission.html")
    if test_path.exists():
        with open(test_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Validation test page not found"}, status_code=404)

@app.get("/test-36-performance", response_class=HTMLResponse)
async def serve_test_36():
    """Serve Test 36: API Performance Test"""
    test_path = Path("test_36_performance.html")
    if test_path.exists():
        with open(test_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Test 36 performance page not found"}, status_code=404)

@app.get("/test-37-malformed", response_class=HTMLResponse)
async def serve_test_37():
    """Serve Test 37: Malformed API Requests Test"""
    test_path = Path("test_37_malformed_requests.html")
    if test_path.exists():
        with open(test_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Test 37 malformed requests page not found"}, status_code=404)

@app.get("/test-38-filtering", response_class=HTMLResponse)
async def serve_test_38():
    """Serve Test 38: Status History Filtering Test"""
    test_path = Path("test_38_status_filtering.html")
    if test_path.exists():
        with open(test_path, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Test 38 status filtering page not found"}, status_code=404)

# API Endpoints for Measure Sheet Data
@app.get("/api/measure-sheets")
async def get_measure_sheets():
    """Get all measure sheets"""
    try:
        measure_sheets = db.get_all_measure_sheets()
        return {"success": True, "data": measure_sheets}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/measure-sheets")
async def create_measure_sheet(payload: dict):
    """Create a new measure sheet"""
    try:
        result = db.create_draft_measure_sheet(payload)
        return result
    except Exception as e:
        return {"success": False, "error": str(e), "message": "Failed to create measure sheet"}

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

@app.get("/api/measure-sheets/count-by-project")
async def count_measures_by_project(project_number: str = Query(..., description="Project number to count measures for")):
    """Count existing measure sheets for a given project number"""
    try:
        count = db.count_measures_by_project_number(project_number)
        return {"success": True, "count": count, "project_number": project_number}
    except Exception as e:
        print(f"❌ Error counting measures by project: {str(e)}")
        return {"success": False, "error": str(e), "count": 0}

@app.get("/api/measure-sheets/by-project")
async def get_measures_by_project(project_number: str = Query(..., description="Project number to search for")):
    """Get all measure sheets for a given project number"""
    try:
        measures = db.get_measures_by_project_number(project_number)
        return {"success": True, "measures": measures, "count": len(measures), "project_number": project_number}
    except Exception as e:
        print(f"❌ Error getting measures by project: {str(e)}")
        return {"success": False, "error": str(e), "measures": []}

@app.post("/api/test-validation")
async def test_validation_logic(payload: dict):
    """Test the validation logic with sample data"""
    try:
        # This would normally use the same validation logic as the frontend
        # For now, just return a success message
        return {
            "success": True, 
            "message": "Validation test endpoint working",
            "received_data": payload
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/measure-sheet/{measure_id}/submit-final")
async def submit_final_measurements(measure_id: str, data: dict):
    """Submit final measurements with email notification and PDF generation"""
    try:
        # Check for duplicate submission
        submission_key = f"{measure_id}_{datetime.now().strftime('%Y%m%d_%H%M')}"
        if submission_key in recent_submissions:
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
        
        # Update final measure status to "Completed" using status management service
        try:
            from src.core.services.status_management_service import StatusManagementService
            status_service = StatusManagementService()
            success, message = status_service.update_final_status(
                int(measure_id), 
                "Completed", 
                submitted_by,
                "Final measurements submitted and approved"
            )
            if not success:
                pass  # Status update failed
        except Exception as e:
            pass  # Status management service error
        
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
            # Re-fetch the measure sheet data AFTER saving final measurements
            updated_measure_sheet = db.get_measure_sheet_by_id(measure_id)
            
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

            # Generate PDF in temp directory for download
            pdf_success = False
            pdf_path = None
            pdf_filename = None
            try:
                pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_sheet_id, "temp")
                print(f"PDF generated: {pdf_path}")
                if pdf_path and os.path.exists(pdf_path):
                    print(f"✅ PDF path exists: {os.path.exists(pdf_path)}")
                    print(f"📏 PDF file size: {os.path.getsize(pdf_path) if os.path.exists(pdf_path) else 'N/A'} bytes")
                    pdf_success = True
                    pdf_filename = os.path.basename(pdf_path)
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

            # Add download URL to response if PDF was generated successfully
            if pdf_success and pdf_filename:
                result["pdf_filename"] = pdf_filename
                result["download_url"] = f"/api/download-pdf/{pdf_filename}"

        return result
    except Exception as e:
        print(f"Error creating initial measure sheet: {e}")
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to create initial measure sheet"
        }

@app.post("/api/measure-sheet/draft")
async def save_draft_measure_sheet(payload: dict):
    """Save a draft measure sheet with relaxed validation"""
    try:
        # Log the incoming payload for debugging
        print(f"📝 Draft save request received")
        print(f"Customer: {payload.get('customer_info', {}).get('first_name')} {payload.get('customer_info', {}).get('last_name')}")

        result = db.create_draft_measure_sheet(payload)

        # Log the result
        if result.get("success"):
            print(f"✅ Draft saved successfully: {result.get('measure_sheet_id')}")
        else:
            print(f"❌ Draft save failed: {result.get('error')}")
            print(f"Full error details: {result}")

        return result
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"❌ CRITICAL ERROR saving draft measure sheet:")
        print(f"Error: {e}")
        print(f"Traceback:\n{error_trace}")
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__,
            "message": "Failed to save draft measure sheet"
        }

# TEMPORARILY REMOVED SEARCH FUNCTIONALITY
# @app.get("/api/measure-sheet/lookup")
# async def lookup_measure_sheets(customer_name: str = None, measure_id: str = None, status: str = None):
#     """Lookup measure sheets by various criteria - TEMPORARILY DISABLED"""
#     return {
#         "success": False,
#         "error": "Search functionality temporarily disabled for server stability",
#         "message": "Please use the direct measure sheet endpoints"
#     }

# NEW SEARCH ENDPOINTS
from src.core.controllers.search_controller import SearchController

search_controller = SearchController()

@app.get("/api/search/measure-sheets")
async def search_measure_sheets(
    search_type: str = Query(..., description="Search type: 'id', 'customer', 'status', or 'all'"),
    search_value: str = Query(..., description="Search value"),
    include_customer_data: bool = Query(True, description="Include customer data (for 'id' searches)"),
    limit: int = Query(50, description="Limit results (for 'customer', 'status', 'all' searches)"),
    offset: int = Query(0, description="Offset for pagination (for 'all' searches)")
):
    """Unified measure sheet search endpoint"""
    kwargs = {
        'include_customer_data': include_customer_data,
        'limit': limit,
        'offset': offset
    }
    return search_controller.search_measure_sheets(search_type, search_value, **kwargs)

@app.get("/api/search/measure-sheet/form-population")
async def search_measure_sheet_for_form_population(
    measure_id: str = Query(..., description="Measure sheet ID or Project Number to search for")
):
    """Search measure sheet for form population with complete customer data"""
    return search_controller.search_for_form_population(measure_id)

@app.get("/api/search/measure-sheet/select-version")
async def select_measure_sheet_version(
    measure_sheet_id: str = Query(..., description="Specific measure sheet ID to select")
):
    """Select a specific version of a measure sheet for form population"""
    return search_controller.select_version_for_form_population(measure_sheet_id)

@app.get("/api/search/measure-sheet/final-measure-population")
async def search_measure_sheet_for_final_measure_population(
    measure_id: str = Query(..., description="Measure sheet ID or Project Number to search for")
):
    """Search measure sheet for final measure sheet population with both Initial and Final data"""
    return search_controller.search_for_final_measure_population(measure_id)

@app.get("/api/search/suggestions")
async def get_search_suggestions(
    search_term: str = Query(..., description="Partial search term"),
    search_type: str = Query("customer", description="Search type for suggestions")
):
    """Get search suggestions based on partial input"""
    return search_controller.get_search_suggestions(search_term, search_type)

# LEGACY ENDPOINT FOR BACKWARD COMPATIBILITY
@app.get("/api/measure-sheet/lookup")
async def lookup_measure_sheets(
    customer_name: str = Query(None, description="Customer name to search for"),
    measure_id: str = Query(None, description="Measure sheet ID to search for"),
    status: str = Query(None, description="Status to filter by")
):
    """Legacy measure sheet lookup endpoint - now uses new search controller"""
    if measure_id:
        return search_controller.search_measure_sheets("id", measure_id)
    elif customer_name:
        return search_controller.search_measure_sheets("customer", customer_name)
    elif status:
        return search_controller.search_measure_sheets("status", status)
    else:
        return search_controller.search_measure_sheets("all", "")

@app.get("/api/measure-sheet/{measure_id}/edit")
async def get_measure_sheet_for_edit(measure_id: str):
    """Get measure sheet data for editing"""
    try:
        result = db.get_measure_sheet_for_edit(measure_id)
        return result
    except Exception as e:
        print(f"Error getting measure sheet for edit: {e}")
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to get measure sheet for editing"
        }

@app.put("/api/measure-sheet/{measure_id}/update")
async def update_measure_sheet(measure_id: str, payload: dict):
    """Update an existing measure sheet"""
    try:
        # Check if this is a finalization (status change to 'Finalized')
        sheet_metadata = payload.get('sheet_metadata', {})
        new_status = sheet_metadata.get('measure_status', 'Draft')
        
        # Get current measure sheet to check if status is changing
        current_measure_sheet = db.get_measure_sheet_by_id(measure_id)
        current_status = current_measure_sheet.get('measure_status', 'Draft') if current_measure_sheet else 'Draft'
        
        # Debug: Log the payload being received
        # Update the measure sheet
        result = db.update_measure_sheet(measure_id, payload)

        # Track status change in history if status changed
        if result["success"] and new_status != current_status:
            try:
                from src.core.services.status_management_service import StatusManagementService
                status_service = StatusManagementService()

                # Get who made the change (from sheet_metadata or use a default)
                changed_by = sheet_metadata.get('created_by', 'System')

                # Record the status change in history (status already updated by db.update_measure_sheet)
                history_success, history_message = status_service.record_status_history(
                    measure_sheet_id=int(measure_id),
                    status_type='initial',
                    old_status=current_status,
                    new_status=new_status,
                    changed_by=changed_by,
                    notes=f"Initial measure sheet status changed via form submission"
                )

                if history_success:
                    print(f"✅ Status history recorded: {current_status} → {new_status} by {changed_by}")
                else:
                    print(f"⚠️ Failed to record status history: {history_message}")
            except Exception as e:
                print(f"⚠️ Warning: Could not record status history: {str(e)}")

        # Send email notification if measure sheet is being finalized
        email_sent = False
        if result["success"] and new_status == 'Finalized' and current_status != 'Finalized':
            try:
                # Get updated measure sheet data
                updated_measure_sheet = db.get_measure_sheet_by_id(measure_id)
                
                # Use the email service to send to admin/supervisor emails
                email_sent = email_service.send_initial_measure_sheet_notification(
                    measure_sheet_id=measure_id,
                    customer_name=updated_measure_sheet.get('customer_name', 'Unknown'),
                    created_by=updated_measure_sheet.get('created_by', 'Unknown')
                )
                if email_sent:
                    print(f"✅ Email notification sent to admin/supervisor for initial measure sheet finalization")
                else:
                    print(f"⚠️ Failed to send email notification")
            except Exception as e:
                print(f"❌ Error sending email notification: {e}")
        
        # Add email_sent to result if measure sheet was finalized
        if new_status == 'Finalized' and current_status != 'Finalized':
            result["email_sent"] = email_sent
        
        return result
    except Exception as e:
        print(f"Error updating measure sheet: {e}")
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to update measure sheet"
        }

@app.post("/api/measure-sheet/{measure_id}/final-measurements")
async def save_final_measurements(measure_id: str, payload: dict):
    """Save or submit final measurements for a measure sheet"""
    try:
        print(f"🔄 FINAL-MEASUREMENTS ENDPOINT CALLED for measure_id: {measure_id}")
        print(f"📊 Request payload: {payload}")
        
        # Extract data from payload
        final_measurements = payload.get('final_measurements', [])
        final_notes = payload.get('final_notes', '')
        is_draft = payload.get('is_draft', True)
        
        # Check for rapid duplicate submissions (5-second cooldown)
        if not is_draft:
            current_time = datetime.now()
            lock_key = f"final_submit_{measure_id}"
            
            if lock_key in submission_locks:
                time_diff = (current_time - submission_locks[lock_key]).total_seconds()
                if time_diff < 5:  # 5-second cooldown
                    return {
                        "success": False,
                        "error": "Duplicate submission prevented",
                        "message": f"Please wait {5 - int(time_diff)} seconds before submitting again. This prevents duplicate processing."
                    }
            
            # Set the lock
            submission_locks[lock_key] = current_time
            
            # Clean up old locks (older than 1 minute)
            for key, timestamp in list(submission_locks.items()):
                if (current_time - timestamp).total_seconds() > 60:
                    del submission_locks[key]
        
        if not final_measurements:
            return {
                "success": False,
                "error": "No final measurements provided",
                "message": "Please provide final measurements data"
            }
        
        # Validate measure sheet exists and is finalized
        print(f"🔍 Looking for measure sheet: {measure_id}")
        measure_sheet = db.get_measure_sheet_by_id(measure_id)
        print(f"🔍 Measure sheet result: {measure_sheet}")
        
        if not measure_sheet:
            return {
                "success": False,
                "error": "Measure sheet not found",
                "message": f"Measure sheet {measure_id} does not exist"
            }
        
        # Note: We no longer block submissions for non-finalized measure sheets at the API level
        # The frontend displays an inline warning and disables buttons if not finalized
        # This allows the API to handle the request, and the frontend controls the user experience

        # Check if final measure sheet is already completed (prevent duplicate submissions)
        if not is_draft and measure_sheet.get('final_measure_status') == 'Completed':
            return {
                "success": False,
                "error": "Measure sheet already completed",
                "message": f"Measure sheet {measure_id} has already been completed and cannot be submitted again. Current final status: {measure_sheet.get('final_measure_status', 'Unknown')}"
            }
        
        # Update final measurements
        result = db.update_final_measurements_batch(measure_id, final_measurements, is_draft, final_notes)
        
        if result["success"]:
            message = "Draft saved successfully" if is_draft else "Final measurements submitted successfully"
            
            # Send email notification only for final submissions (not drafts)
            email_sent = False
            if not is_draft:
                try:
                    # Use the email service to send to admin/supervisor emails
                    email_sent = email_service.send_final_measure_notification(
                        measure_sheet_data=measure_sheet,
                        submitted_by="Installer"
                    )
                    if email_sent:
                        print(f"✅ Email notification sent to admin/supervisor for final measurements")
                    else:
                        print(f"⚠️ Failed to send email notification")
                except Exception as e:
                    print(f"❌ Error sending email notification: {e}")
            
            return {
                "success": True,
                "message": message,
                "email_sent": email_sent,
                "data": {
                    "measure_sheet_id": measure_id,
                    "success_count": result["success_count"],
                    "error_count": result["error_count"],
                    "total_count": result["total_count"]
                }
            }
        else:
            return {
                "success": False,
                "error": "Failed to save final measurements",
                "message": f"Only {result['success_count']} of {result['total_count']} measurements were saved",
                "data": result
            }
            
    except Exception as e:
        print(f"❌ Error in final measurements endpoint: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": "An error occurred while saving final measurements"
        }

# Dashboard and Status Management Endpoints
@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics for measure sheet statuses (with caching)"""
    try:
        # Check if cache is valid
        current_time = time.time()
        if (dashboard_stats_cache["data"] is not None and
            dashboard_stats_cache["timestamp"] is not None and
            current_time - dashboard_stats_cache["timestamp"] < dashboard_stats_cache["ttl"]):
            # Return cached data
            return {
                "success": True,
                "data": dashboard_stats_cache["data"],
                "cached": True
            }

        # Cache miss or expired - fetch fresh data
        from src.core.services.status_management_service import StatusManagementService
        status_service = StatusManagementService()
        stats = status_service.get_dashboard_stats()

        # Update cache
        dashboard_stats_cache["data"] = stats
        dashboard_stats_cache["timestamp"] = current_time

        return {
            "success": True,
            "data": stats,
            "cached": False
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/measure-sheet/{measure_id}/status-history")
async def get_measure_sheet_status_history(measure_id: str, status_type: str = None):
    """Get status history for a measure sheet"""
    try:
        # Validate measure_id is numeric
        try:
            measure_id_int = int(measure_id)
        except ValueError:
            return JSONResponse(
                status_code=422,
                content={
                    "success": False,
                    "error": "Invalid measure sheet ID",
                    "message": f"Measure sheet ID must be a valid integer, received: {measure_id}"
                }
            )

        from src.core.services.status_management_service import StatusManagementService
        status_service = StatusManagementService()
        history = status_service.get_status_history(measure_id_int, status_type)

        return {
            "success": True,
            "data": history
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )

@app.get("/api/measure-sheets/by-status")
async def get_measure_sheets_by_status(initial_status: str = None, final_status: str = None):
    """Get measure sheets filtered by status"""
    try:
        from src.core.services.status_management_service import StatusManagementService
        status_service = StatusManagementService()
        measure_sheets = status_service.get_measure_sheets_by_status(initial_status, final_status)
        
        return {
            "success": True,
            "data": measure_sheets
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

# PDF Generation Endpoint - Generate and view PDFs without sending emails
@app.get("/api/generate-pdf/{measure_id}")
async def generate_pdf(measure_id: str, pdf_type: str = "final"):
    """
    Generate and view PDFs without sending emails
    
    Args:
        measure_id: The measure sheet ID
        pdf_type: 'final' or 'initial' - which type of PDF to generate
    """
    try:
        print(f"🔍 Testing {pdf_type} PDF generation for measure sheet: {measure_id}")
        
        # Get measure sheet data using search service (same as Initial PDF)
        from src.core.services.measure_sheet_search_service import MeasureSheetSearchService
        search_service = MeasureSheetSearchService()
        measure_sheet_result = search_service.search_by_id(measure_id)
        
        if not measure_sheet_result or not measure_sheet_result.get('success'):
            return {
                "success": False,
                "error": "Measure sheet not found",
                "message": f"Measure sheet {measure_id} does not exist. Please verify the measure sheet ID and try again."
            }

        # Extract the actual measure sheet data from the result (same as Initial PDF)
        data_list = measure_sheet_result.get('data', [])
        if not data_list or len(data_list) == 0:
            return {
                "success": False,
                "error": "Measure sheet not found",
                "message": f"Measure sheet {measure_id} does not exist. Please verify the measure sheet ID and try again."
            }

        measure_sheet = data_list[0]

        # Validate status before generating PDF
        if pdf_type == "initial":
            # For Initial Measure PDFs, require Finalized status
            if measure_sheet.get('measure_status') != 'Finalized':
                current_status = measure_sheet.get('measure_status') or 'Draft'
                return {
                    "success": False,
                    "error": "Cannot generate Initial Measure PDF",
                    "message": f"Initial Measure Sheet {measure_id} must be Finalized before generating PDF. Current status: {current_status}"
                }
        else:
            # For Final Measure PDFs, require both Initial Finalized and Final Completed
            initial_status = measure_sheet.get('measure_status') or 'Draft'
            final_status = measure_sheet.get('final_measure_status') or 'Not Started'

            if initial_status != 'Finalized' or final_status != 'Completed':
                return {
                    "success": False,
                    "error": "Cannot generate Final Measure PDF",
                    "message": f"Measure Sheet {measure_id}: Initial Measure must be Finalized (currently: {initial_status}) AND Final Measure must be Completed (currently: {final_status})"
                }

        # Generate PDF filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        pdf_filename = f"{pdf_type}_measure_sheet_{measure_id}_{timestamp}.pdf"
        pdf_path = f"temp/{pdf_filename}"
        
        # Ensure temp directory exists
        os.makedirs("temp", exist_ok=True)
        
        if pdf_type == "initial":
            # Generate Initial Measure Sheet PDF in temp directory
            try:
                pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_id, "temp")
                if pdf_path:
                    # Extract filename from path
                    filename = os.path.basename(pdf_path)
                    return {
                        "success": True,
                        "message": "Initial PDF generated successfully",
                        "pdf_path": pdf_path,
                        "pdf_filename": filename,
                        "download_url": f"/api/download-pdf/{filename}"
                    }
                else:
                    return {
                        "success": False,
                        "error": "Initial PDF generation failed",
                        "message": "Failed to generate Initial PDF file"
                    }
            except Exception as e:
                error_msg = str(e)
                # Check if it's a "not found" or "does not exist" error
                if "not found" in error_msg.lower() or "does not exist" in error_msg.lower():
                    return {
                        "success": False,
                        "error": "Measure sheet not found",
                        "message": f"Measure sheet {measure_id} does not exist. Please verify the measure sheet ID and try again."
                    }
                else:
                    return {
                        "success": False,
                        "error": "Initial PDF generation failed",
                        "message": f"Failed to generate Initial PDF: {error_msg}"
                    }
        else:
            # Generate Final Measure Sheet PDF (existing logic)
            # Get line items for the measure sheet - need both Initial and Final
            from src.core.controllers.search_controller import SearchController
            search_controller = SearchController()
            line_items_result = search_controller.search_for_final_measure_population(measure_id)
            
            if not line_items_result.get('success'):
                return {
                    "success": False,
                    "error": "Failed to retrieve line items",
                    "message": line_items_result.get('message', 'Unknown error')
                }
            
            # Combine measure sheet data with line items (using search service field names)
            pdf_data = {
                'measure_sheet_id': measure_sheet.get('measure_sheet_id'),
                'customer_name': measure_sheet.get('customer_name', 'N/A'),
                'project_number': measure_sheet.get('project_number', 'N/A'),
                'full_address': measure_sheet.get('full_address', 'N/A'),  # Use full_address directly
                'customer_email': measure_sheet.get('customer_email', 'N/A'),  # Use customer_email directly
                'customer_phone': measure_sheet.get('customer_phone', 'N/A'),  # Use customer_phone directly
                'created_by': measure_sheet.get('created_by', 'N/A'),
                'manufacturers': measure_sheet.get('manufacturers', []),
                'final_notes': measure_sheet.get('final_notes', ''),  # Add final notes
                'status': measure_sheet.get('status', 'Draft'),  # Initial measure status
                'final_measure_status': measure_sheet.get('final_measure_status', 'Not Started'),  # Final measure status
                'lines': line_items_result.get('line_items', [])
            }
            
            # Generate PDF
            success = pdf_service.generate_measure_sheet_pdf(pdf_data, pdf_path)
            
            if success:
                # Return the PDF file path for download
                return {
                    "success": True,
                    "message": "Final PDF generated successfully",
                    "pdf_path": pdf_path,
                    "pdf_filename": pdf_filename,
                    "download_url": f"/api/download-pdf/{pdf_filename}"
                }
            else:
                return {
                    "success": False,
                    "error": "Final PDF generation failed",
                    "message": "Failed to generate Final PDF file"
                }
            
    except Exception as e:
        print(f"❌ Error in PDF test endpoint: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": "An error occurred while generating PDF"
        }

@app.get("/api/download-pdf/{filename}")
async def download_pdf(filename: str, background_tasks: BackgroundTasks):
    """
    Download a generated PDF file
    """
    try:
        pdf_path = f"temp/{filename}"

        if not os.path.exists(pdf_path):
            return {
                "success": False,
                "error": "PDF file not found",
                "message": f"PDF file {filename} does not exist"
            }

        # Add background task to delete PDF after download (with 5 second delay to ensure download completes)
        background_tasks.add_task(delete_pdf_after_delay, pdf_path, delay=5)

        # Return the PDF file for download
        from fastapi.responses import FileResponse
        return FileResponse(
            path=pdf_path,
            filename=filename,
            media_type='application/pdf'
        )

    except Exception as e:
        print(f"❌ Error downloading PDF: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": "An error occurred while downloading PDF"
        }

def delete_pdf_after_delay(pdf_path: str, delay: int = 5):
    """
    Delete a PDF file after a delay to ensure download completes

    Args:
        pdf_path: Path to the PDF file
        delay: Delay in seconds before deletion
    """
    import time
    time.sleep(delay)
    try:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
            print(f"*** Auto-deleted PDF after download: {pdf_path}")
    except Exception as e:
        print(f"*** WARNING: Failed to auto-delete PDF: {pdf_path}, Error: {str(e)}")

# Note: PDF cleanup scheduler and scheduled_pdf_cleanup function moved to top of file
# using modern FastAPI lifespan context manager

# Database Configuration
# Database settings are now handled by environment variables in the database modules
# MYSQLUSER, MYSQLPASSWORD, MYSQLHOST, MYSQLPORT, MYSQLDATABASE are loaded from .env file

# Application Settings
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# ============================================================================
# NO EXECUTION CODE - Railway uses Procfile to start the server
# ============================================================================
# Production: Railway Procfile runs: uvicorn main:app --host 0.0.0.0 --port $PORT
# Local dev: Run manually with: uvicorn main:app --reload --port 8000

