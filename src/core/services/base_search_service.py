#!/usr/bin/env python3
"""
Base Search Service for STH_ERP_V2
Provides common search functionality and error handling
"""

import logging
from typing import Dict, List, Any, Optional
from sqlalchemy import text
from ..database.db import db_manager

# Setup logging
logger = logging.getLogger(__name__)

class BaseSearchService:
    """Base class for all search operations"""
    
    def __init__(self):
        self.db_manager = db_manager
    
    def execute_search(self, query: str, params: dict, limit: int = 50) -> dict:
        """Execute a search query with consistent error handling"""
        try:
            with self.db_manager.get_session() as session:
                connection = session.connection()
                result = connection.execute(text(query), params)
                rows = result.fetchall()
                
                return {
                    "success": True,
                    "data": rows,
                    "count": len(rows)
                }
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Search operation failed"
            }
    
    def execute_search_with_mapping(self, query: str, params: dict, row_mapper: callable, limit: int = 50) -> dict:
        """Execute a search query and map results using a custom mapper function"""
        try:
            with self.db_manager.get_session() as session:
                connection = session.connection()
                result = connection.execute(text(query), params)
                rows = result.fetchall()
                
                # Apply custom mapping to each row
                mapped_data = [row_mapper(row) for row in rows]
                
                return {
                    "success": True,
                    "data": mapped_data,
                    "count": len(mapped_data)
                }
        except Exception as e:
            logger.error(f"Search with mapping failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Search operation failed"
            }
    
    def build_search_query(self, base_query: str, conditions: List[str], params: dict) -> str:
        """Build a search query with dynamic conditions"""
        query = base_query
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        return query
    
    def add_pagination(self, query: str, limit: int = 50, offset: int = 0) -> str:
        """Add pagination to a query"""
        return f"{query} LIMIT {limit} OFFSET {offset}"
    
    def add_ordering(self, query: str, order_by: str = "created_at DESC") -> str:
        """Add ordering to a query"""
        return f"{query} ORDER BY {order_by}"
