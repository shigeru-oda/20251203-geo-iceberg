"""
FastAPI application entry point.
Provides REST API for polygon data and serves the frontend.
"""
import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pathlib import Path
from backend.routers import polygons, health
from backend.config.logging_config import setup_logging, get_logger
from backend.middleware import RequestLoggingMiddleware

# Configure logging
setup_logging()
logger = get_logger(__name__)

# Create FastAPI application
app = FastAPI(
    title="Iceberg Geo Map Application",
    description="Web application for visualizing Geometry and Geography data types in Apache Iceberg v3",
    version="1.0.0"
)

logger.info("Initializing FastAPI application")

# Include routers
app.include_router(polygons.router)
app.include_router(health.router)
logger.info("API routers registered")

# Add request logging middleware
app.add_middleware(RequestLoggingMiddleware)
logger.info("Request logging middleware added")

# Configure CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)
logger.info("CORS middleware configured")


# Global exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Handle HTTP exceptions with consistent error response format.
    
    Args:
        request: The incoming request
        exc: The HTTPException that was raised
        
    Returns:
        JSONResponse: Formatted error response
    """
    logger.error(f"HTTP {exc.status_code} error on {request.url.path}: {exc.detail}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": f"http_{exc.status_code}",
            "message": str(exc.detail),
            "details": {
                "path": str(request.url.path),
                "method": request.method
            }
        }
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """
    Handle ValueError exceptions (validation errors).
    
    Args:
        request: The incoming request
        exc: The ValueError that was raised
        
    Returns:
        JSONResponse: Formatted error response with 400 status
    """
    logger.error(f"Validation error on {request.url.path}: {str(exc)}")
    
    return JSONResponse(
        status_code=400,
        content={
            "error": "validation_error",
            "message": str(exc),
            "details": {
                "path": str(request.url.path),
                "method": request.method
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle all other unhandled exceptions.
    
    Args:
        request: The incoming request
        exc: The exception that was raised
        
    Returns:
        JSONResponse: Formatted error response with 500 status
    """
    logger.error(f"Unhandled exception on {request.url.path}: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "message": "An unexpected error occurred",
            "details": {
                "path": str(request.url.path),
                "method": request.method,
                "error_type": type(exc).__name__
            }
        }
    )

# Mount static files for frontend
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")
    logger.info(f"Mounted static files from {frontend_path}")
else:
    logger.warning(f"Frontend directory not found at {frontend_path}")


@app.get("/")
async def root():
    """
    Serve the main frontend HTML page.
    
    Returns:
        FileResponse: The index.html file
    """
    index_path = frontend_path / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    else:
        raise HTTPException(status_code=404, detail="Frontend not found")


@app.get("/api")
async def api_root():
    """
    API root endpoint providing basic information.
    
    Returns:
        dict: API information
    """
    return {
        "name": "Iceberg Geo Map API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/api/health",
            "geometry_polygons": "/api/polygons/geometry",
            "geography_polygons": "/api/polygons/geography"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
