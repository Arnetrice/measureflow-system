#!/usr/bin/env python3
"""
Database utilities for materials and product lines
Supports dynamic material fetching for dropdowns
"""

import logging
from typing import List, Optional
from sqlalchemy import select, distinct, text
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

class ProductLine:
    """Product line model for database queries"""
    __tablename__ = 'product_lines'
    
    # This is a placeholder - in a real implementation, this would be a proper SQLAlchemy model
    # For now, we'll use raw SQL queries to get the materials

def get_material_fallback(for_type: str = "window") -> List[str]:
    """
    Get fallback materials for a given type
    
    Args:
        for_type: "window" or "door"
        
    Returns:
        List of fallback materials
    """
    if for_type == "window":
        return ["Vinyl", "Aluminum"]
    elif for_type == "door":
        return ["Vinyl", "Aluminum"]
    else:
        return ["Vinyl", "Aluminum"]

async def get_distinct_frame_materials(session: AsyncSession, for_type: str = "window") -> List[str]:
    """
    Get distinct frame materials from product_lines table (fully async)
    
    Args:
        session: Async database session
        for_type: "window" or "door" to filter by unit type category
        
    Returns:
        List of distinct frame materials
    """
    try:
        # Build the query based on type using proper joins
        if for_type == "window":
            query = text("""
                SELECT DISTINCT pl.frame_material
                FROM product_lines pl
                JOIN product_features pf ON pl.product_line_id = pf.product_line_id
                JOIN unit_types ut ON ut.unit_type_id = pf.unit_type_id
                WHERE pl.frame_material IS NOT NULL
                    AND LOWER(ut.category) LIKE 'window'
                ORDER BY pl.frame_material
            """)
        elif for_type == "door":
            query = text("""
                SELECT DISTINCT pl.frame_material
                FROM product_lines pl
                JOIN product_features pf ON pl.product_line_id = pf.product_line_id
                JOIN unit_types ut ON ut.unit_type_id = pf.unit_type_id
                WHERE pl.frame_material IS NOT NULL
                    AND LOWER(ut.category) LIKE 'door'
                ORDER BY pl.frame_material
            """)
        else:
            query = text("""
                SELECT DISTINCT pl.frame_material
                FROM product_lines pl
                WHERE pl.frame_material IS NOT NULL
                ORDER BY pl.frame_material
            """)
        
        result = await session.execute(query)
        materials = [row[0] for row in result.fetchall()]
        
        logger.info(f"Retrieved {len(materials)} distinct frame materials for {for_type}")
        return materials
        
    except Exception as e:
        logger.error(f"Error retrieving frame materials: {e}")
        return get_material_fallback(for_type)

async def get_material_categories(session: AsyncSession) -> List[str]:
    """
    Get distinct material categories for dynamic UI filtering (async version)
    
    Args:
        session: Async database session
        
    Returns:
        List of distinct material categories
    """
    try:
        query = text("""
            SELECT DISTINCT product_category 
            FROM product_lines 
            WHERE product_category IS NOT NULL 
            ORDER BY product_category
        """)
        
        result = await session.execute(query)
        categories = [row[0] for row in result.fetchall()]
        
        logger.info(f"Retrieved {len(categories)} distinct material categories")
        return categories
        
    except Exception as e:
        logger.error(f"Error retrieving material categories: {e}")
        return ["Window", "Door"]  # Fallback categories



 