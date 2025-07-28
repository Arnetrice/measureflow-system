from fastapi import APIRouter, Form
from fastapi.responses import JSONResponse
from pathlib import Path
from fastapi.responses import HTMLResponse

# Create API router for orders
router = APIRouter()

TEMPLATES_DIR = Path(__file__).parent / "templates"

# Serve order processing home page
@router.get("/orders/home", response_class=HTMLResponse)
async def order_processing_home():
    order_page = TEMPLATES_DIR / "order_processing_home.html"
    if order_page.exists():
        with open(order_page, "r", encoding="utf-8") as file:
            return HTMLResponse(content=file.read())
    else:
        return JSONResponse(content={"error": "Order Processing page not found"}, status_code=404)

# Route for Form Submission
@router.post("/submit")
async def submit_form(
    order_number: str = Form(...),
    customer_first_name: str = Form(...),
    customer_last_name: str = Form(...),
    customer_email: str = Form(...),
    customer_primary_phone_number: str = Form(...),
    customer_secondary_phone_number: str = Form(...),
    company_name: str = Form(...),
    company_email: str = Form(...),
    company_primary_phone_number: str = Form(...),
    company_secondary_phone_number: str = Form(...),
    order_date: str = Form(...),
    delivery_date: str = Form(...),
    product_category: str = Form(...),
    window_product_style: str = Form(None),
    door_product_style: str = Form(None),
    shape_product_style: str = Form(None),
    product_width: float = Form(...),
    product_height: float = Form(...),
    product_quantity: int = Form(...),
    product_frame_type: str = Form(...),
    product_frame_color: str = Form(...),
    product_grid_type: str = Form(...),
    product_vendor: str = Form(...)
):
    return JSONResponse(
        content={
            "message": "Form submitted successfully!",
            "data": {
                "order_number": order_number,
                "customer_first_name": customer_first_name,
                "customer_last_name": customer_last_name,
                "customer_email": customer_email,
                "customer_primary_phone_number": customer_primary_phone_number,
                "customer_secondary_phone_number": customer_secondary_phone_number,
                "company_name": company_name,
                "company_email": company_email,
                "company_primary_phone_number": company_primary_phone_number,
                "company_secondary_phone_number": company_secondary_phone_number,
                "order_date": order_date,
                "delivery_date": delivery_date,
                "product_category": product_category,
                "window_product_style": window_product_style,
                "door_product_style": door_product_style,
                "shape_product_style": shape_product_style,
                "product_width": product_width,
                "product_height": product_height,
                "product_quantity": product_quantity,
                "product_frame_type": product_frame_type,
                "product_frame_color": product_frame_color,
                "product_grid_type": product_grid_type,
                "product_vendor": product_vendor
            }
        }
    )
