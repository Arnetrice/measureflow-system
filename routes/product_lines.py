#!/usr/bin/env python3
"""
API routes for product lines filtering
Provides filtered product lines based on selected materials
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from sqlalchemy import text

router = APIRouter(prefix="/product-lines", tags=["product-lines"])

@router.get("/filter", response_model=List[Dict[str, Any]])
async def get_filtered_product_lines(
    material: str,
    unit_type_category: str = "window"
):
    """
    Get filtered product lines by material and unit type category
    
    Args:
        material: Selected frame material (e.g., "Vinyl", "Aluminum")
        unit_type_category: "window" or "door"
        
    Returns:
        List of filtered product lines with their details
    """
    try:
        from src.core.database.db import db_manager
        
        async with db_manager.get_async_session() as session:
            # Query to get filtered product lines
            query = text("""
                SELECT DISTINCT 
                    pl.product_line_id,
                    pl.name,
                    pl.description,
                    pl.frame_material,
                    v.vendor_name,
                    ut.name as unit_type_name,
                    ut.category as unit_type_category
                FROM product_lines pl
                JOIN product_features pf ON pl.product_line_id = pf.product_line_id
                JOIN unit_types ut ON ut.unit_type_id = pf.unit_type_id
                JOIN vendors v ON pl.vendor_id = v.vendor_id
                WHERE pl.frame_material = :material
                    AND LOWER(ut.category) = LOWER(:unit_type_category)
                ORDER BY v.vendor_name, pl.name
            """)
            
            result = await session.execute(query, {
                "material": material,
                "unit_type_category": unit_type_category
            })
            
            product_lines = []
            for row in result.fetchall():
                product_lines.append({
                    "product_line_id": row[0],
                    "name": row[1],
                    "description": row[2],
                    "frame_material": row[3],
                    "vendor_name": row[4],
                    "unit_type_name": row[5],
                    "unit_type_category": row[6]
                })
            
            return product_lines
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error filtering product lines: {str(e)}")

@router.get("/vendors", response_model=List[str])
async def get_vendors_by_material(
    material: str,
    unit_type_category: str = "window"
):
    """
    Get vendors that offer products with the selected material
    
    Args:
        material: Selected frame material
        unit_type_category: "window" or "door"
        
    Returns:
        List of vendor names
    """
    try:
        from src.core.database.db import db_manager
        
        async with db_manager.get_async_session() as session:
            query = text("""
                SELECT DISTINCT v.vendor_name
                FROM product_lines pl
                JOIN product_features pf ON pl.product_line_id = pf.product_line_id
                JOIN unit_types ut ON ut.unit_type_id = pf.unit_type_id
                JOIN vendors v ON pl.vendor_id = v.vendor_id
                WHERE pl.frame_material = :material
                    AND LOWER(ut.category) = LOWER(:unit_type_category)
                ORDER BY v.vendor_name
            """)
            
            result = await session.execute(query, {
                "material": material,
                "unit_type_category": unit_type_category
            })
            
            vendors = [row[0] for row in result.fetchall()]
            return vendors
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting vendors: {str(e)}")

@router.get("/unit-types", response_model=List[str])
async def get_unit_types_by_material(
    material: str,
    unit_type_category: str = "window"
):
    """
    Get unit types available for the selected material
    
    Args:
        material: Selected frame material
        unit_type_category: "window" or "door"
        
    Returns:
        List of unit type names
    """
    try:
        from src.core.database.db import db_manager
        
        async with db_manager.get_async_session() as session:
            query = text("""
                SELECT DISTINCT ut.name
                FROM product_lines pl
                JOIN product_features pf ON pl.product_line_id = pf.product_line_id
                JOIN unit_types ut ON ut.unit_type_id = pf.unit_type_id
                WHERE pl.frame_material = :material
                    AND LOWER(ut.category) = LOWER(:unit_type_category)
                ORDER BY ut.name
            """)
            
            result = await session.execute(query, {
                "material": material,
                "unit_type_category": unit_type_category
            })
            
            unit_types = [row[0] for row in result.fetchall()]
            return unit_types
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting unit types: {str(e)}") 