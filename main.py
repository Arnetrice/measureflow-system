from fastapi import FastAPI, Query, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from pathlib import Path
from fastapi.templating import Jinja2Templates
# from slides import router as slides_router
# from orders import router as orders_router
import sys
import os
from datetime import datetime
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

# Fix Windows console encoding to support emoji/unicode characters
if os.name == 'nt':  # Windows
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.database.change_order_db import ChangeOrderDB
from core.database.db import db_manager
from core.database.customer_db import CustomerDB
from core.database.inventory_db import InventoryDB
from core.email.notification_service import EmailNotificationService
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

app = FastAPI()

# Add custom exception handler to return JSON errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch all exceptions and return JSON instead of HTML"""
    import traceback
    print(f"GLOBAL EXCEPTION HANDLER CAUGHT: {exc}")
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": str(exc),
            "message": "An internal server error occurred",
            "type": type(exc).__name__
        }
    )

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database connection during FastAPI startup
@app.on_event("startup")
async def startup_event():
    """Initialize database connection during FastAPI startup"""
    from core.database.db import initialize_db
    import logging
    logger = logging.getLogger(__name__)
    try:
        initialize_db()
        logger.info("✅ Database initialized during FastAPI startup")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database during startup: {e}")
        raise

# Global submission lock to prevent rapid duplicate submissions
submission_locks = {}

# Helper function to normalize measure sheet ID input
def normalize_measure_id(measure_id: str) -> str:
    """
    Normalize measure sheet ID to support P-, M-, or numeric formats

    Converts:
    - M-11111 -> P-11111 (replace M- with P-)
    - P-11111 -> P-11111 (keep as-is)
    - 11111 -> 11111 (keep numeric as-is)

    Returns the normalized measure ID for database lookup
    """
    if not measure_id:
        return measure_id

    # Convert to string and strip whitespace
    measure_id = str(measure_id).strip().upper()

    # If starts with M-, convert to P-
    if measure_id.startswith('M-'):
        return 'P-' + measure_id[2:]

    # Otherwise return as-is (handles P-XXXXX and numeric IDs)
    return measure_id

# Cache control headers to prevent caching (with PWA exceptions)
@app.middleware("http")
async def add_cache_control_headers(request: Request, call_next):
    response = await call_next(request)

    # Allow caching for PWA files (service worker, manifest, icons)
    pwa_paths = [
        '/service-worker.js',
        '/static/service-worker.js',
        '/static/manifest.json',
        '/manifest.json',
        '/static/icons/',
        '/static/favicon.ico'
    ]

    # Check if this is a PWA-related file
    is_pwa_file = any(request.url.path.startswith(path) for path in pwa_paths)

    if is_pwa_file:
        # Allow service worker and PWA assets to be cached for 1 hour
        response.headers["Cache-Control"] = "public, max-age=3600"
        # Remove no-cache headers if they exist
        if "Pragma" in response.headers:
            del response.headers["Pragma"]
        if "Expires" in response.headers:
            del response.headers["Expires"]
    else:
        # Disable caching for all other responses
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
    def file_response(self, full_path, stat_result, scope, *args, **kwargs):
        response = super().file_response(full_path, stat_result, scope, *args, **kwargs)

        # Allow caching for PWA-related files
        file_path = str(full_path).replace('\\', '/')

        # Check if this is a PWA file (icons, manifest, service worker)
        is_pwa_file = (
            '/icons/' in file_path or
            'manifest.json' in file_path or
            'service-worker.js' in file_path or
            'favicon.ico' in file_path
        )

        if is_pwa_file:
            # Allow PWA assets to be cached for 1 hour
            response.headers["Cache-Control"] = "public, max-age=3600"
            # Remove no-cache headers if they exist
            if "Pragma" in response.headers:
                del response.headers["Pragma"]
            if "Expires" in response.headers:
                del response.headers["Expires"]
        else:
            # No cache for other static files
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
change_order_db = ChangeOrderDB()

# Initialize email and PDF services
email_service = EmailNotificationService()
pdf_service = MeasureSheetPDF()

# Track recent submissions to prevent duplicate PDF generation
recent_submissions = {}

# Register routes from separate files
# app.include_router(slides_router)
# app.include_router(orders_router)

# Import and register window defaults router
from routes import window_defaults
app.include_router(window_defaults.router)

# Import and register door defaults router
from routes import door_defaults
app.include_router(door_defaults.router)

# Import and register materials router
from routes import materials
app.include_router(materials.router)

# Import and register product lines router
from routes import product_lines
app.include_router(product_lines.router)

# Route for home page
@app.get("/", response_class=HTMLResponse)
async def serve_home(request: Request):
    """Serve the home/welcome page"""
    try:
        return templates.TemplateResponse(
            "home.html",
            {"request": request},
            headers={"Content-Type": "text/html; charset=utf-8"}
        )
    except Exception as e:
        print(f"Error serving home page: {e}")
        return HTMLResponse(
            content=f"<html><body><h1>Error loading home page</h1><p>{str(e)}</p></body></html>",
            status_code=500
        )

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

# PWA Routes
@app.get("/offline", response_class=HTMLResponse)
async def serve_offline(request: Request):
    """Serve the offline fallback page"""
    return templates.TemplateResponse("offline.html", {"request": request})

@app.get("/service-worker.js")
async def serve_service_worker():
    """Serve the service worker JavaScript file"""
    try:
        sw_path = Path(__file__).parent / "static" / "service-worker.js"
        print(f"[PWA] Attempting to serve service worker from: {sw_path}")
        print(f"[PWA] Service worker exists: {sw_path.exists()}")

        if not sw_path.exists():
            print(f"[PWA ERROR] Service worker file not found at {sw_path}")
            raise HTTPException(status_code=404, detail="Service worker not found")

        return FileResponse(
            path=str(sw_path),
            media_type="application/javascript",
            headers={
                "Cache-Control": "public, max-age=3600",
                "Service-Worker-Allowed": "/"
            }
        )
    except Exception as e:
        print(f"[PWA ERROR] Error serving service worker: {e}")
        raise

@app.get("/manifest.json")
async def serve_manifest():
    """Serve the PWA manifest file"""
    try:
        manifest_path = Path(__file__).parent / "static" / "manifest.json"
        print(f"[PWA] Attempting to serve manifest from: {manifest_path}")
        print(f"[PWA] Manifest exists: {manifest_path.exists()}")

        if not manifest_path.exists():
            print(f"[PWA ERROR] Manifest file not found at {manifest_path}")
            raise HTTPException(status_code=404, detail="Manifest not found")

        return FileResponse(
            path=str(manifest_path),
            media_type="application/manifest+json",
            headers={"Cache-Control": "public, max-age=3600"}
        )
    except Exception as e:
        print(f"[PWA ERROR] Error serving manifest: {e}")
        raise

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
        print(f"INFO: Creating new measure sheet with payload: {payload}")
        result = db.create_draft_measure_sheet(payload)
        print(f"SUCCESS: Creation result: {result}")
        return result
    except Exception as e:
        print(f"ERROR: Error creating measure sheet: {str(e)}")
        return {"success": False, "error": str(e), "message": "Failed to create measure sheet"}

@app.get("/api/measure-sheet/{measure_id}")
async def get_measure_sheet(measure_id: str):
    """Get specific measure sheet by ID (supports P-, M-, or numeric IDs)"""
    try:
        # Normalize M-XXXXX to P-XXXXX for database lookup
        measure_id = normalize_measure_id(measure_id)
        measure_sheet = db.get_measure_sheet_by_id(measure_id)
        if measure_sheet:
            return {"success": True, "data": measure_sheet}
        else:
            return {"success": False, "error": "Measure sheet not found"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def _resolve_measure_sheet_id(measure_id: str) -> Optional[int]:
    """
    Resolve a measure identifier (numeric id or project_number like P-12345)
    into a `measure_sheet_id` integer.
    """
    with db_manager.get_session() as session:
        connection = session.connection()
        normalized = normalize_measure_id(measure_id)

        # If numeric, try by measure_sheet_id first
        try:
            mid = int(str(normalized).strip())
            query = text("SELECT measure_sheet_id FROM measure_sheets WHERE measure_sheet_id = :mid")
            row = connection.execute(query, {"mid": mid}).fetchone()
            if row:
                return int(row[0])
        except Exception:
            pass

        query = text(
            """
            SELECT measure_sheet_id
            FROM measure_sheets
            WHERE project_number = :project_number
            LIMIT 1
            """
        )
        row = connection.execute(query, {"project_number": normalized}).fetchone()
        return int(row[0]) if row else None


@app.get("/api/measure-sheet/{measure_id}/change-orders")
async def list_change_orders(measure_id: str):
    """List change orders for a measure sheet (newest first)."""
    try:
        resolved_id = _resolve_measure_sheet_id(measure_id)
        if not resolved_id:
            return {"success": False, "error": "Measure sheet not found"}

        items = change_order_db.list_change_orders_for_measure_sheet(resolved_id)
        open_co_count = change_order_db.get_open_co_count(resolved_id)
        return {
            "success": True,
            "measure_sheet_id": resolved_id,
            "open_co_count": open_co_count,
            "change_orders": items,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/measure-sheet/{measure_id}/change-orders")
async def create_and_submit_change_order(measure_id: str, payload: dict):
    """
    Create a Change Order in Draft and attempt Draft -> Submitted transition.

    Email is sent only after confirmed successful transition update, gated by email_sent_at.
    If email fails, the CO remains Draft (email_sent_at stays NULL) so retry can re-attempt.
    """
    try:
        resolved_id = _resolve_measure_sheet_id(measure_id)
        if not resolved_id:
            return {"success": False, "error": "Measure sheet not found"}

        allowed_phases = [
            "During Initial Measure",
            "During Final Measure",
            "During Installation",
            "Other",
        ]
        phase = payload.get("phase")
        if phase not in allowed_phases:
            return {"success": False, "error": "Invalid phase"}

        notes = payload.get("notes") or ""
        if not notes.strip():
            return {"success": False, "error": "Notes are required"}

        submitted_by = payload.get("submitted_by") or payload.get("created_by") or "Installer"
        created_by = payload.get("created_by") or submitted_by

        field_changes = payload.get("field_changes") or []
        if not isinstance(field_changes, list):
            return {"success": False, "error": "field_changes must be a list"}

        # Ensure field shape (backend will validate field_name against real DB columns).
        normalized_fields = []
        for fc in field_changes:
            if not isinstance(fc, dict):
                continue
            if not fc.get("field_name"):
                continue
            normalized_fields.append(
                {
                    "field_name": fc.get("field_name"),
                    "old_value": fc.get("old_value"),
                    "new_value": fc.get("new_value"),
                }
            )

        # Create Draft record + fields (no email yet).
        co_id = change_order_db.create_change_order_draft(
            measure_sheet_id=resolved_id,
            phase=phase,
            notes=notes,
            created_by=created_by,
            field_changes=normalized_fields,
        )

        # Resolve customer name for email content.
        with db_manager.get_session() as session:
            connection = session.connection()
            customer_query = text(
                """
                SELECT CONCAT(c.first_name, ' ', c.last_name) as customer_name
                FROM measure_sheets ms
                JOIN customers c ON ms.customer_id = c.customer_id
                WHERE ms.measure_sheet_id = :measure_sheet_id
                """
            )
            customer_row = connection.execute(customer_query, {"measure_sheet_id": resolved_id}).fetchone()
            customer_name = customer_row[0] if customer_row else "Unknown"

        submitted_at = datetime.now()

        # Idempotency guard: only send when email_sent_at is NULL.
        co = change_order_db.get_change_order_for_id(co_id)
        if not co:
            return {"success": False, "error": "Failed to load created change order"}
        if co.get("email_sent_at"):
            # Shouldn't happen for fresh CO, but respects the spec guard.
            return {"success": True, "change_order_id": co_id, "co_status": co.get("co_status")}

        send_ok = email_service.send_change_order_notification(
            customer_name=customer_name,
            measure_sheet_id=resolved_id,
            phase=phase,
            notes=notes,
            submitted_by=submitted_by,
            submitted_at=submitted_at,
            field_changes=normalized_fields,
        )

        if send_ok:
            # Transition Draft -> Submitted and set email_sent_at only after confirmed send.
            change_order_db.submit_change_order(
                change_order_id=co_id,
                submitted_by=submitted_by,
                submitted_at=submitted_at,
                email_sent_at=submitted_at,
            )

            return {
                "success": True,
                "change_order_id": co_id,
                "co_status": "Submitted",
            }

        return {
            "success": True,
            "change_order_id": co_id,
            "co_status": "Draft",
            "email_sent": False,
            "message": "Email send failed; change order remains Draft for retry.",
        }

    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/change-orders/{change_order_id}/submit")
async def submit_existing_change_order(change_order_id: int, payload: dict):
    """Retry transition Draft -> Submitted for an existing CO (email gated by email_sent_at)."""
    try:
        co = change_order_db.get_change_order_for_id(int(change_order_id))
        if not co:
            return {"success": False, "error": "Change order not found"}

        # Only Draft can transition in-app.
        if co.get("co_status") != "Draft":
            return {"success": False, "error": "Change order is not in Draft state"}

        # Spec guard: if email_sent_at is set, do not send.
        if co.get("email_sent_at"):
            return {"success": True, "change_order_id": change_order_id, "co_status": co.get("co_status")}

        phase = co.get("phase")
        notes = payload.get("notes") or co.get("notes") or ""
        submitted_by = payload.get("submitted_by") or "Installer"

        # If caller provided updated notes, update only while still Draft.
        if payload.get("notes") is not None:
            change_order_db.update_change_order_notes_if_draft(change_order_id=int(change_order_id), notes=notes)

        measure_sheet_id = co.get("measure_sheet_id")

        # Resolve customer name for email content.
        with db_manager.get_session() as session:
            connection = session.connection()
            customer_query = text(
                """
                SELECT CONCAT(c.first_name, ' ', c.last_name) as customer_name
                FROM measure_sheets ms
                JOIN customers c ON ms.customer_id = c.customer_id
                WHERE ms.measure_sheet_id = :measure_sheet_id
                """
            )
            customer_row = connection.execute(customer_query, {"measure_sheet_id": measure_sheet_id}).fetchone()
            customer_name = customer_row[0] if customer_row else "Unknown"

        # Build field_changes list for email from stored rows.
        stored_fields = co.get("fields") or []
        field_changes = [
            {
                "field_name": f.get("field_name"),
                "old_value": f.get("old_value"),
                "new_value": f.get("new_value"),
            }
            for f in stored_fields
        ]

        submitted_at = datetime.now()

        send_ok = email_service.send_change_order_notification(
            customer_name=customer_name,
            measure_sheet_id=measure_sheet_id,
            phase=phase,
            notes=notes,
            submitted_by=submitted_by,
            submitted_at=submitted_at,
            field_changes=field_changes,
        )

        if send_ok:
            change_order_db.submit_change_order(
                change_order_id=int(change_order_id),
                submitted_by=submitted_by,
                submitted_at=submitted_at,
                email_sent_at=submitted_at,
            )

            return {"success": True, "change_order_id": change_order_id, "co_status": "Submitted"}

        return {
            "success": True,
            "change_order_id": change_order_id,
            "co_status": "Draft",
            "email_sent": False,
            "message": "Email send failed; change order remains Draft for retry.",
        }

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
        print(f"ERROR: Error counting measures by project: {str(e)}")
        return {"success": False, "error": str(e), "count": 0}

@app.get("/api/measure-sheets/by-project")
async def get_measures_by_project(project_number: str = Query(..., description="Project number to search for")):
    """Get all measure sheets for a given project number (supports P-, M-, or numeric IDs)"""
    try:
        # Normalize M-XXXXX to P-XXXXX for database lookup
        project_number = normalize_measure_id(project_number)
        measures = db.get_measures_by_project_number(project_number)
        return {"success": True, "measures": measures, "count": len(measures), "project_number": project_number}
    except Exception as e:
        print(f"ERROR: Error getting measures by project: {str(e)}")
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
    """Submit final measurements with email notification and PDF generation (supports P-, M-, or numeric IDs)"""
    try:
        # Normalize M-XXXXX to P-XXXXX for database lookup
        measure_id = normalize_measure_id(measure_id)
        print(f"INFO: SUBMIT-FINAL ENDPOINT CALLED for measure_id: {measure_id}")
        print(f"DATA: Request data: {data}")

        # Check for duplicate submission
        submission_key = f"{measure_id}_{datetime.now().strftime('%Y%m%d_%H%M')}"
        if submission_key in recent_submissions:
            print(f"WARNING: Duplicate submission detected for {measure_id}, skipping PDF generation")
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

        # Validate that initial measure is finalized before allowing final submission
        initial_status = measure_sheet.get('measure_status', 'Draft')
        if initial_status != 'Finalized':
            return {
                "success": False,
                "error": "Initial measure not finalized",
                "message": f"Cannot submit final measurements. Initial measure must be finalized first. Current status: {initial_status}"
            }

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
                print(f"WARNING: Could not update final measure status: {message}")
        except Exception as e:
            print(f"WARNING: Status management service error: {str(e)}")
        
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
            print(f"SUCCESS: Successfully updated {success_count} measurements")

            # Re-fetch the measure sheet data AFTER saving final measurements
            updated_measure_sheet = db.get_measure_sheet_by_id(measure_id)
            print(f"INFO: Re-fetched measure sheet data")

            # Generate PDF using same data assembly as /api/generate-pdf
            pdf_filename = f"final_measure_sheet_{measure_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            pdf_path = f"temp/{pdf_filename}"
            print(f"PDF: Generating PDF: {pdf_path}")

            # Ensure temp directory exists
            os.makedirs("temp", exist_ok=True)

            try:
                from src.core.services.measure_sheet_search_service import MeasureSheetSearchService
                from src.core.controllers.search_controller import SearchController
                search_service = MeasureSheetSearchService()
                search_controller = SearchController()
                ms_result = search_service.search_by_id(measure_id)
                ms_data = ms_result.get('data', [{}])[0] if ms_result and ms_result.get('data') else {}
                line_items_result = search_controller.search_for_final_measure_population(measure_id)
                pdf_data = {
                    'measure_sheet_id': ms_data.get('measure_sheet_id'),
                    'customer_name': ms_data.get('customer_name', 'N/A'),
                    'project_number': ms_data.get('project_number', 'N/A'),
                    'version': ms_data.get('version', '1'),
                    'full_address': ms_data.get('full_address', 'N/A'),
                    'customer_email': ms_data.get('customer_email', 'N/A'),
                    'customer_phone': ms_data.get('customer_phone', 'N/A'),
                    'created_by': ms_data.get('created_by', 'N/A'),
                    'manufacturers': ms_data.get('manufacturers', []),
                    'general_notes': ms_data.get('general_notes', ''),
                    'final_notes': ms_data.get('final_notes', ''),
                    'final_measure_status': ms_data.get('final_measure_status', 'Not Started'),
                    'branch': ms_data.get('branch', 'Tampa'),
                    'lift_scaffold': ms_data.get('lift_scaffold', False),
                    'pool_screen': ms_data.get('pool_screen', False),
                    'roof_access': ms_data.get('roof_access', False),
                    'finance': ms_data.get('finance', False),
                    'lines': line_items_result.get('line_items', [])
                }
                pdf_success = pdf_service.generate_measure_sheet_pdf(pdf_data, pdf_path)
                print(f"PDF: PDF generation result: {pdf_success}")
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
                    print(f"SUCCESS: PDF path exists: {os.path.exists(pdf_path)}")
                    print(f"INFO: PDF file size: {os.path.getsize(pdf_path) if os.path.exists(pdf_path) else 'N/A'} bytes")
                    pdf_success = True
                else:
                    print(f"ERROR: PDF path is None or file doesn't exist")
            except Exception as e:
                print(f"Error generating PDF: {e}")
                pdf_path = None

            # Send email notification
            try:
                print(f"EMAIL: Sending email with PDF path: {pdf_path}")
                pn = payload.get('sheet_metadata', {}).get('project_number') or None
                ms_for_email = db.get_measure_sheet_by_id(str(measure_sheet_id))
                email_service.send_initial_measure_sheet_notification(
                    measure_sheet_id=measure_sheet_id,
                    customer_name=f"{payload['customer_info']['first_name']} {payload['customer_info']['last_name']}",
                    created_by=payload['sheet_metadata']['created_by'],
                    project_number=pn or (ms_for_email.get('project_number') if ms_for_email else None),
                    pdf_path=pdf_path if pdf_success else None,
                    measure_sheet_data=ms_for_email,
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

@app.post("/api/measure-sheet/draft")
async def save_draft_measure_sheet(payload: dict):
    """Save a draft measure sheet with relaxed validation"""
    try:
        result = db.create_draft_measure_sheet(payload)
        return result
    except Exception as e:
        print(f"Error saving draft measure sheet: {e}")
        return {
            "success": False,
            "error": str(e),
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
    """Update an existing measure sheet (supports P-, M-, or numeric IDs)"""
    try:
        # Normalize M-XXXXX to P-XXXXX for database lookup
        measure_id = normalize_measure_id(measure_id)

        # Check if this is a finalization (status change to 'Finalized')
        sheet_metadata = payload.get('sheet_metadata', {})
        new_status = sheet_metadata.get('measure_status', 'Draft')
        
        # Get current measure sheet to check if status is changing
        current_measure_sheet = db.get_measure_sheet_by_id(measure_id)
        current_status = current_measure_sheet.get('status', 'Draft') if current_measure_sheet else 'Draft'
        
        # Debug: Log the payload being received
        print(f"DEBUG: Payload received for measure sheet {measure_id}:")
        print(f"   includes_windows: {payload.get('includes_windows')} (type: {type(payload.get('includes_windows'))})")
        print(f"   includes_sgd: {payload.get('includes_sgd')} (type: {type(payload.get('includes_sgd'))})")
        print(f"   includes_swing_door: {payload.get('includes_swing_door')} (type: {type(payload.get('includes_swing_door'))})")
        print(f"   includes_spec_door: {payload.get('includes_spec_door')} (type: {type(payload.get('includes_spec_door'))})")
        print(f"   window_same_material: {payload.get('window_same_material')} (type: {type(payload.get('window_same_material'))})")
        print(f"   sgd_same_material: {payload.get('sgd_same_material')} (type: {type(payload.get('sgd_same_material'))})")
        print(f"\nDEBUG: Swing Door fields:")
        print(f"   swing_door_same_material: {payload.get('swing_door_same_material')}")
        print(f"   default_swing_door_same_material: {payload.get('default_swing_door_same_material')}")
        print(f"   swing_door_same_frame_color: {payload.get('swing_door_same_frame_color')}")
        print(f"   default_swing_door_same_frame_color: {payload.get('default_swing_door_same_frame_color')}")
        print(f"   swing_door_same_glass_rating: {payload.get('swing_door_same_glass_rating')}")
        print(f"   default_swing_door_same_glass_rating: {payload.get('default_swing_door_same_glass_rating')}")
        print(f"   swing_door_same_glass_makeup: {payload.get('swing_door_same_glass_makeup')}")
        print(f"   default_swing_door_same_glass_makeup: {payload.get('default_swing_door_same_glass_makeup')}")
        print(f"   swing_door_same_glass_color: {payload.get('swing_door_same_glass_color')}")
        print(f"   default_swing_door_same_glass_color: {payload.get('default_swing_door_same_glass_color')}")
        print(f"   swing_door_same_privacy_glass: {payload.get('swing_door_same_privacy_glass')}")
        print(f"   default_swing_door_same_privacy_glass: {payload.get('default_swing_door_same_privacy_glass')}")
        print(f"\nDEBUG: Specialty Door fields:")
        print(f"   spec_door_same_material: {payload.get('spec_door_same_material')}")
        print(f"   default_spec_door_same_material: {payload.get('default_spec_door_same_material')}")
        print(f"   spec_door_same_frame_color: {payload.get('spec_door_same_frame_color')}")
        print(f"   default_spec_door_same_frame_color: {payload.get('default_spec_door_same_frame_color')}")
        print(f"   spec_door_same_glass_rating: {payload.get('spec_door_same_glass_rating')}")
        print(f"   default_spec_door_same_glass_rating: {payload.get('default_spec_door_same_glass_rating')}")
        print(f"   spec_door_same_glass_makeup: {payload.get('spec_door_same_glass_makeup')}")
        print(f"   default_spec_door_same_glass_makeup: {payload.get('default_spec_door_same_glass_makeup')}")
        print(f"   spec_door_same_glass_color: {payload.get('spec_door_same_glass_color')}")
        print(f"   default_spec_door_same_glass_color: {payload.get('default_spec_door_same_glass_color')}")
        print(f"   spec_door_same_privacy_glass: {payload.get('spec_door_same_privacy_glass')}")
        print(f"   default_spec_door_same_privacy_glass: {payload.get('default_spec_door_same_privacy_glass')}")
        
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
                    print(f"SUCCESS: Status history recorded: {current_status} -> {new_status} by {changed_by}")
                else:
                    print(f"WARNING: Failed to record status history: {history_message}")
            except Exception as e:
                print(f"WARNING: Could not record status history: {str(e)}")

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
                    created_by=updated_measure_sheet.get('created_by', 'Unknown'),
                    project_number=updated_measure_sheet.get('project_number'),
                    measure_sheet_data=updated_measure_sheet,
                )
                if email_sent:
                    print(f"SUCCESS: Email notification sent to admin/supervisor for initial measure sheet finalization")
                else:
                    print(f"WARNING: Failed to send email notification")
            except Exception as e:
                print(f"ERROR: Error sending email notification: {e}")
        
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
    """Save or submit final measurements for a measure sheet (supports P-, M-, or numeric IDs)"""
    try:
        # Normalize M-XXXXX to P-XXXXX for database lookup
        measure_id = normalize_measure_id(measure_id)
        print(f"INFO: FINAL-MEASUREMENTS ENDPOINT CALLED for measure_id: {measure_id}")
        print(f"DATA: Request payload: {payload}")
        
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
        print(f"DEBUG: Looking for measure sheet: {measure_id}")
        measure_sheet = db.get_measure_sheet_by_id(measure_id)
        print(f"DEBUG: Measure sheet result: {measure_sheet}")
        
        if not measure_sheet:
            return {
                "success": False,
                "error": "Measure sheet not found",
                "message": f"Measure sheet {measure_id} does not exist"
            }
        
        # Check if initial measure sheet is finalized
        if measure_sheet.get('measure_status') != 'Finalized':
            return {
                "success": False,
                "error": "Initial measure sheet must be finalized first",
                "message": f"Initial measure sheet {measure_id} must be finalized before final measurements can be entered. Current status: {measure_sheet.get('measure_status', 'Unknown')}"
            }
        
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
                        print(f"SUCCESS: Email notification sent to admin/supervisor for final measurements")
                    else:
                        print(f"WARNING: Failed to send email notification")
                except Exception as e:
                    print(f"ERROR: Error sending email notification: {e}")
            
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
        print(f"ERROR: Error in final measurements endpoint: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": "An error occurred while saving final measurements"
        }

@app.post("/api/measure-sheet/{measure_id}/resend-email")
async def resend_measure_email(measure_id: str, payload: dict):
    """Resend email notification for an initial or final measure sheet without changing any data or status"""
    try:
        measure_id = normalize_measure_id(measure_id)
        email_type = payload.get('type')

        if email_type not in ('initial', 'final'):
            return {"success": False, "error": "type must be 'initial' or 'final'"}

        measure_sheet = db.get_measure_sheet_by_id(measure_id)
        if not measure_sheet:
            return {"success": False, "error": f"Measure sheet {measure_id} not found"}

        from src.core.email.notification_service import EmailNotificationService
        email_service = EmailNotificationService()

        # Generate PDF for attachment using the same logic as /api/generate-pdf
        pdf_path = None
        pdf_success = False
        try:
            os.makedirs("temp", exist_ok=True)
            if email_type == 'initial':
                pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_id, "temp")
            else:
                from src.core.services.measure_sheet_search_service import MeasureSheetSearchService
                from src.core.controllers.search_controller import SearchController
                search_service = MeasureSheetSearchService()
                search_controller = SearchController()
                ms_result = search_service.search_by_id(measure_id)
                ms_data = ms_result.get('data', [{}])[0] if ms_result and ms_result.get('data') else {}
                line_items_result = search_controller.search_for_final_measure_population(measure_id)
                pdf_data = {
                    'measure_sheet_id': ms_data.get('measure_sheet_id'),
                    'customer_name': ms_data.get('customer_name', 'N/A'),
                    'project_number': ms_data.get('project_number', 'N/A'),
                    'version': ms_data.get('version', '1'),
                    'full_address': ms_data.get('full_address', 'N/A'),
                    'customer_email': ms_data.get('customer_email', 'N/A'),
                    'customer_phone': ms_data.get('customer_phone', 'N/A'),
                    'created_by': ms_data.get('created_by', 'N/A'),
                    'manufacturers': ms_data.get('manufacturers', []),
                    'general_notes': ms_data.get('general_notes', ''),
                    'final_notes': ms_data.get('final_notes', ''),
                    'final_measure_status': ms_data.get('final_measure_status', 'Not Started'),
                    'branch': ms_data.get('branch', 'Tampa'),
                    'lift_scaffold': ms_data.get('lift_scaffold', False),
                    'pool_screen': ms_data.get('pool_screen', False),
                    'roof_access': ms_data.get('roof_access', False),
                    'finance': ms_data.get('finance', False),
                    'lines': line_items_result.get('line_items', [])
                }
                pdf_filename = f"final_measure_sheet_{measure_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                pdf_path = f"temp/{pdf_filename}"
                if not pdf_service.generate_measure_sheet_pdf(pdf_data, pdf_path):
                    pdf_path = None
            if pdf_path and os.path.exists(pdf_path):
                pdf_success = True
        except Exception as e:
            print(f"PDF generation error during resend: {e}")
            pdf_path = None

        if email_type == 'initial':
            email_sent = email_service.send_initial_measure_sheet_notification(
                measure_sheet_id=measure_id,
                customer_name=measure_sheet.get('customer_name', 'Unknown'),
                created_by=measure_sheet.get('created_by', 'Unknown'),
                project_number=measure_sheet.get('project_number'),
                measure_sheet_data=measure_sheet,
                pdf_path=pdf_path if pdf_success else None,
            )
        else:
            email_sent = email_service.send_final_measure_notification(
                measure_sheet_data=measure_sheet,
                submitted_by="Installer",
                pdf_path=pdf_path if pdf_success else None,
            )

        # Clean up temp PDF
        if pdf_path and os.path.exists(pdf_path):
            try:
                os.remove(pdf_path)
            except Exception:
                pass

        if email_sent:
            return {"success": True, "message": "Email resent successfully"}
        else:
            return {"success": False, "error": "Email failed to send"}

    except Exception as e:
        print(f"Error resending email: {e}")
        return {"success": False, "error": str(e)}

# Dashboard and Status Management Endpoints
@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics for measure sheet statuses"""
    try:
        from src.core.services.status_management_service import StatusManagementService
        status_service = StatusManagementService()
        stats = status_service.get_dashboard_stats()
        
        return {
            "success": True,
            "data": stats
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/measure-sheet/{measure_id}/status-history")
async def get_measure_sheet_status_history(measure_id: str, status_type: str = None):
    """Get status history for a measure sheet"""
    try:
        from src.core.services.status_management_service import StatusManagementService
        status_service = StatusManagementService()
        history = status_service.get_status_history(int(measure_id), status_type)
        
        return {
            "success": True,
            "data": history
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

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
    Generate and view PDFs without sending emails (supports P-, M-, or numeric IDs)

    Args:
        measure_id: The measure sheet ID (accepts P-11111, M-11111, or 11111)
        pdf_type: 'final' or 'initial' - which type of PDF to generate
    """
    print("=" * 80)
    print(f"GENERATE_PDF FUNCTION CALLED - measure_id: {measure_id}, pdf_type: {pdf_type}")
    print("=" * 80)
    try:
        # Normalize M-XXXXX to P-XXXXX for database lookup
        measure_id = normalize_measure_id(measure_id)
        print(f"DEBUG: Testing {pdf_type} PDF generation for measure sheet: {measure_id}")
        
        # Get measure sheet data using search service (same as Initial PDF)
        from src.core.services.measure_sheet_search_service import MeasureSheetSearchService
        search_service = MeasureSheetSearchService()
        measure_sheet_result = search_service.search_by_id(measure_id)
        
        if not measure_sheet_result or not measure_sheet_result.get('success'):
            return {
                "success": False,
                "error": "Measure sheet not found",
                "message": f"Measure sheet {measure_id} does not exist"
            }
        
        # Extract the actual measure sheet data from the result (same as Initial PDF)
        measure_sheet = measure_sheet_result.get('data', [{}])[0] if measure_sheet_result.get('data') else {}

        # Validate status for final PDF generation
        if pdf_type == "final":
            initial_status = measure_sheet.get('measure_status', 'Draft')
            print(f"DEBUG: PDF Generation - measure_id: {measure_id}, pdf_type: {pdf_type}, initial_status: {initial_status}")
            print(f"DEBUG: Full measure_sheet data keys: {list(measure_sheet.keys())}")
            if initial_status != 'Finalized':
                print(f"WARNING: Blocking final PDF generation - Status is '{initial_status}', not 'Finalized'")
                return {
                    "success": False,
                    "error": "Initial measure not finalized",
                    "message": f"Cannot generate final PDF. Initial measure must be finalized first. Current status: {initial_status}"
                }

        # Generate PDF filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        pdf_filename = f"{pdf_type}_measure_sheet_{measure_id}_{timestamp}.pdf"
        pdf_path = f"temp/{pdf_filename}"

        # Ensure temp directory exists
        os.makedirs("temp", exist_ok=True)

        if pdf_type == "initial":
            # Generate Initial Measure Sheet PDF in temp directory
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
                'version': measure_sheet.get('version', '1'),  # Add version
                'full_address': measure_sheet.get('full_address', 'N/A'),  # Use full_address directly
                'customer_email': measure_sheet.get('customer_email', 'N/A'),  # Use customer_email directly
                'customer_phone': measure_sheet.get('customer_phone', 'N/A'),  # Use customer_phone directly
                'created_by': measure_sheet.get('created_by', 'N/A'),
                'manufacturers': measure_sheet.get('manufacturers', []),
                'general_notes': measure_sheet.get('general_notes', ''),  # Add initial notes
                'final_notes': measure_sheet.get('final_notes', ''),  # Add final notes
                'final_measure_status': measure_sheet.get('final_measure_status', 'Not Started'),  # Add final status
                'branch': measure_sheet.get('branch', 'Tampa'),  # Add branch
                'lift_scaffold': measure_sheet.get('lift_scaffold', False),
                'pool_screen': measure_sheet.get('pool_screen', False),
                'roof_access': measure_sheet.get('roof_access', False),
                'finance': measure_sheet.get('finance', False),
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
        print(f"ERROR in PDF test endpoint: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": "An error occurred while generating PDF"
        }

@app.get("/api/download-pdf/{filename}")
async def download_pdf(filename: str):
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
        
        # Return the PDF file for download
        from fastapi.responses import FileResponse
        return FileResponse(
            path=pdf_path,
            filename=filename,
            media_type='application/pdf',
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
        
    except Exception as e:
        print(f"ERROR downloading PDF: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": "An error occurred while downloading PDF"
        }

# Database Configuration
# Database settings are now handled by environment variables in the database modules
# MYSQLUSER, MYSQLPASSWORD, MYSQLHOST, MYSQLPORT, MYSQLDATABASE are loaded from .env file

# Application Settings
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

# Server startup
if __name__ == "__main__":
    import uvicorn
    import datetime
    import sys
    
    # Clear any cached modules to prevent stale code
    # This helps ensure the latest code is loaded on restart
    modules_to_clear = [mod for mod in sys.modules.keys() if mod.startswith('src.core')]
    for mod in modules_to_clear:
        if mod in sys.modules:
            del sys.modules[mod]
    
    print("Starting STH ERP FastAPI server...")
    print(f"STARTUP TIMESTAMP: {datetime.datetime.now()}")
    print(f"Python executable: {sys.executable}")
    print(f"Python version: {sys.version}")
    print("Server will be available at: http://localhost:8000")
    print("=" * 60)
    
    # Use reload=True for development - automatically restarts on file changes
    # Note: For production, set reload=False and use a process manager
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True, reload_includes=["*.py"])

