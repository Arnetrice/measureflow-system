#!/usr/bin/env python3
"""
Startup script for STH ERP FastAPI application
Run this script to start the local development server
"""

import uvicorn
import os
import sys
from pathlib import Path

def start_server():
    """Start the FastAPI development server"""
    
    # Get the directory where this script is located
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Configuration for Railway deployment
    host = "0.0.0.0"  # Required for Railway - accepts external connections
    port = 8000        # Railway default port
    reload = True      # Enable auto-reload for development
    log_level = "info"
    
    print(f"🚀 Starting STH ERP FastAPI server...")
    print(f"📍 Server will be available at: http://{host}:{port}")
    print(f"🔄 Auto-reload enabled: {reload}")
    print(f"📝 Log level: {log_level}")
    print(f"📁 Working directory: {script_dir}")
    print("\n" + "="*50)
    
    try:
        # Start the server
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=reload,
            log_level=log_level,
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_server() 