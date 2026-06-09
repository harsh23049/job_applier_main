#!/usr/bin/env python3
"""
Smart Resume Optimizer & Job Matcher
Main application entry point using the new modular structure.
"""

if __name__ == "__main__":
    import uvicorn
    
    # Import the modular app
    from app import app
    
    print("🚀 Starting Smart Resume Optimizer with new modular structure...")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🏠 Dashboard: http://localhost:8000/dashboard")
    print("💚 Health Check: http://localhost:8000/health")
    
    # Run the application
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
