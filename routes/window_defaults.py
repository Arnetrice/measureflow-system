"""
Window Defaults API routes
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List
from sqlalchemy.orm import Session

from src.core.database.window_defaults_db import WindowDefaultsDB
from src.core.database.db import db_manager
from schemas.window_defaults import (
    WindowDefaultsCreate, 
    WindowDefaultsUpdate, 
    WindowDefaultsOut, 
    WindowDefaultsWithCustomer
)

router = APIRouter(prefix="/api/window-defaults", tags=["window-defaults"])

def get_db():
    """Dependency to get database session"""
    with db_manager.get_session() as session:
        yield session

@router.post("/", response_model=WindowDefaultsOut)
async def create_window_defaults(
    defaults: WindowDefaultsCreate,
    db: Session = Depends(get_db)
):
    """Create window defaults for a measure sheet"""
    try:
        window_db = WindowDefaultsDB()
        result = window_db.create_window_defaults(
            measure_sheet_id=defaults.measure_sheet_id,
            defaults=defaults.dict(exclude={'measure_sheet_id'})
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result["data"]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create window defaults: {str(e)}")

@router.get("/{measure_sheet_id}", response_model=WindowDefaultsOut)
async def get_window_defaults(
    measure_sheet_id: int,
    db: Session = Depends(get_db)
):
    """Get window defaults for a specific measure sheet"""
    try:
        window_db = WindowDefaultsDB()
        defaults = window_db.get_window_defaults_by_measure_sheet_id(measure_sheet_id)
        
        if not defaults:
            raise HTTPException(status_code=404, detail="Window defaults not found")
        
        return defaults
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get window defaults: {str(e)}")

@router.put("/{measure_sheet_id}", response_model=WindowDefaultsOut)
async def update_window_defaults(
    measure_sheet_id: int,
    defaults: WindowDefaultsUpdate,
    db: Session = Depends(get_db)
):
    """Update window defaults for a measure sheet"""
    try:
        window_db = WindowDefaultsDB()
        result = window_db.update_window_defaults(
            measure_sheet_id=measure_sheet_id,
            defaults=defaults.dict(exclude_unset=True)
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result["data"]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update window defaults: {str(e)}")

@router.delete("/{measure_sheet_id}")
async def delete_window_defaults(
    measure_sheet_id: int,
    db: Session = Depends(get_db)
):
    """Delete window defaults for a measure sheet"""
    try:
        window_db = WindowDefaultsDB()
        result = window_db.delete_window_defaults(measure_sheet_id)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {"message": "Window defaults deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete window defaults: {str(e)}")

@router.get("/", response_model=List[WindowDefaultsWithCustomer])
async def get_all_window_defaults(db: Session = Depends(get_db)):
    """Get all window defaults with customer information"""
    try:
        window_db = WindowDefaultsDB()
        defaults = window_db.get_all_window_defaults()
        
        return defaults
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get window defaults: {str(e)}") 