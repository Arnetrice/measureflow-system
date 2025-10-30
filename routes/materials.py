#!/usr/bin/env python3
"""
API routes for materials and product data
Provides dynamic material fetching for dropdowns
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database.materials_db import (
    get_distinct_frame_materials, 
    get_material_fallback,
    get_material_categories
)
from src.core.database.db import get_async_db_session

router = APIRouter(prefix="/materials", tags=["materials"])

@router.get("/frame", response_model=List[str])
async def get_frame_materials(for_type: str = "window"):
    """
    Get distinct frame materials for dropdowns
    
    Args:
        for_type: "window" or "door" to filter by unit type category
        
    Returns:
        List of distinct frame materials
    """
    try:
        from src.core.database.db import db_manager
        async with db_manager.get_async_session() as session:
            materials = await get_distinct_frame_materials(session, for_type)
            return materials
    except Exception as e:
        # Return fallback materials if database query fails
        return get_material_fallback(for_type)

@router.get("/frame/window", response_model=List[str])
async def get_window_frame_materials():
    """
    Get distinct frame materials for windows
    
    Returns:
        List of distinct window frame materials
    """
    try:
        from src.core.database.db import db_manager
        async with db_manager.get_async_session() as session:
            materials = await get_distinct_frame_materials(session, "window")
            return materials
    except Exception as e:
        # Return fallback materials if database query fails
        return get_material_fallback("window")

@router.get("/frame/door", response_model=List[str])
async def get_door_frame_materials():
    """
    Get distinct frame materials for doors
    
    Returns:
        List of distinct door frame materials
    """
    try:
        from src.core.database.db import db_manager
        async with db_manager.get_async_session() as session:
            materials = await get_distinct_frame_materials(session, "door")
            return materials
    except Exception as e:
        # Return fallback materials if database query fails
        return get_material_fallback("door")

@router.get("/categories", response_model=List[str])
async def get_material_categories_endpoint():
    """
    Get distinct material categories for dynamic UI filtering
    
    Returns:
        List of distinct material categories
    """
    try:
        from src.core.database.db import db_manager
        async with db_manager.get_async_session() as session:
            categories = await get_material_categories(session)
            return categories
    except Exception as e:
        # Return fallback categories if database query fails
        return ["Window", "Door"] 