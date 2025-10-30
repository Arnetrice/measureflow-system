"""
Order management routes
"""
from fastapi import APIRouter

router = APIRouter(prefix="/orders", tags=["orders"])

# TODO: Implement order routes 