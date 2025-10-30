"""
Configuration settings for STH ERP System
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings"""
    
    # Database settings
    DATABASE_URL: str = "mysql+pymysql://user:password@localhost:3306/sth_erp"
    
    # Application settings
    APP_NAME: str = "STH ERP System"
    DEBUG: bool = False
    SECRET_KEY: str = "your-secret-key-here"
    
    # Email settings
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    class Config:
        env_file = ".env"

settings = Settings() 