"""
Reporting routes
"""
from fastapi import APIRouter

router = APIRouter(prefix="/reports", tags=["reports"])

# TODO: Implement report routes 