"""
Inventory management routes
"""
from fastapi import APIRouter

router = APIRouter(prefix="/inventory", tags=["inventory"])

# TODO: Implement inventory routes 