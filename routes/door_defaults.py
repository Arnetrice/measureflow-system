"""
Door Defaults API routes
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List
from sqlalchemy.orm import Session

from src.core.database.door_defaults_db import DoorDefaultsDB
from src.core.database.db import db_manager
from schemas.door_defaults import (
    DoorDefaultsCreate, 
    DoorDefaultsUpdate, 
    DoorDefaultsOut, 
    DoorDefaultsWithCustomer
)

router = APIRouter(prefix="/api/door-defaults", tags=["door-defaults"])

def get_db():
    """Dependency to get database session"""
    with db_manager.get_session() as session:
        yield session

@router.post("/", response_model=DoorDefaultsOut)
async def create_door_defaults(
    defaults: DoorDefaultsCreate,
    db: Session = Depends(get_db)
):
    """Create door defaults for a measure sheet"""
    try:
        door_db = DoorDefaultsDB()
        result = door_db.create_door_defaults(
            measure_sheet_id=defaults.measure_sheet_id,
            defaults=defaults.dict(exclude={'measure_sheet_id'})
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result["data"]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create door defaults: {str(e)}")

@router.get("/{measure_sheet_id}", response_model=DoorDefaultsOut)
async def get_door_defaults(
    measure_sheet_id: int,
    db: Session = Depends(get_db)
):
    """Get door defaults for a specific measure sheet"""
    try:
        door_db = DoorDefaultsDB()
        defaults = door_db.get_door_defaults_by_measure_sheet_id(measure_sheet_id)
        
        if not defaults:
            raise HTTPException(status_code=404, detail="Door defaults not found")
        
        return defaults
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get door defaults: {str(e)}")

@router.put("/{measure_sheet_id}", response_model=DoorDefaultsOut)
async def update_door_defaults(
    measure_sheet_id: int,
    defaults: DoorDefaultsUpdate,
    db: Session = Depends(get_db)
):
    """Update door defaults for a measure sheet"""
    try:
        door_db = DoorDefaultsDB()
        result = door_db.update_door_defaults(
            measure_sheet_id=measure_sheet_id,
            defaults=defaults.dict(exclude_unset=True)
        )
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result["data"]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update door defaults: {str(e)}")

@router.delete("/{measure_sheet_id}")
async def delete_door_defaults(
    measure_sheet_id: int,
    hard_delete: bool = Query(False, description="Perform hard delete instead of soft delete"),
    db: Session = Depends(get_db)
):
    """Delete door defaults for a measure sheet (soft delete by default)"""
    try:
        door_db = DoorDefaultsDB()
        result = door_db.delete_door_defaults(measure_sheet_id, hard_delete=hard_delete)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {"message": result["message"]}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete door defaults: {str(e)}")

@router.post("/{measure_sheet_id}/restore")
async def restore_door_defaults(
    measure_sheet_id: int,
    db: Session = Depends(get_db)
):
    """Restore soft-deleted door defaults"""
    try:
        door_db = DoorDefaultsDB()
        result = door_db.restore_door_defaults(measure_sheet_id)
        
        if not result["success"]:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {"message": result["message"]}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to restore door defaults: {str(e)}")

@router.get("/", response_model=List[DoorDefaultsWithCustomer])
async def get_all_door_defaults(
    include_deleted: bool = Query(False, description="Include soft-deleted records"),
    db: Session = Depends(get_db)
):
    """Get all door defaults with customer information"""
    try:
        door_db = DoorDefaultsDB()
        defaults = door_db.get_all_door_defaults(include_deleted=include_deleted)
        
        return defaults
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get door defaults: {str(e)}") 