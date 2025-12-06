"""
Health check endpoint for monitoring system status.
"""
import logging
from typing import Dict, Any
from fastapi import APIRouter, HTTPException
from backend.repositories.iceberg_repository import IcebergRepository
from backend.init.setup_tables import NAMESPACE, GEOMETRY_TABLE_NAME, GEOGRAPHY_TABLE_NAME

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Check the health status of the web server and Iceberg backend.
    
    Verifies:
    - Web server is running (implicit by responding)
    - Iceberg catalog connectivity
    - Geometry table accessibility
    - Geography table accessibility
    
    Returns:
        dict: Health status information
        
    Raises:
        HTTPException: If system is unhealthy with error details
    """
    health_status = {
        "status": "healthy",
        "web_server": "ok",
        "iceberg_connection": "unknown",
        "tables": {
            "geometry": "unknown",
            "geography": "unknown"
        }
    }
    
    errors = []
    
    try:
        # Test Iceberg connection by initializing repository
        repository = IcebergRepository()
        health_status["iceberg_connection"] = "ok"
        logger.info("Iceberg connection successful")
        
        # Check Geometry table
        try:
            geometry_table = repository.catalog.load_table(
                f"{NAMESPACE}.{GEOMETRY_TABLE_NAME}"
            )
            health_status["tables"]["geometry"] = "ok"
            logger.info("Geometry table accessible")
        except Exception as e:
            health_status["tables"]["geometry"] = "error"
            error_msg = f"Geometry table error: {str(e)}"
            errors.append(error_msg)
            logger.error(error_msg)
        
        # Check Geography table
        try:
            geography_table = repository.catalog.load_table(
                f"{NAMESPACE}.{GEOGRAPHY_TABLE_NAME}"
            )
            health_status["tables"]["geography"] = "ok"
            logger.info("Geography table accessible")
        except Exception as e:
            health_status["tables"]["geography"] = "error"
            error_msg = f"Geography table error: {str(e)}"
            errors.append(error_msg)
            logger.error(error_msg)
            
    except Exception as e:
        health_status["iceberg_connection"] = "error"
        error_msg = f"Iceberg connection failed: {str(e)}"
        errors.append(error_msg)
        logger.error(error_msg)
    
    # Determine overall status
    if errors:
        health_status["status"] = "unhealthy"
        health_status["errors"] = errors
        logger.warning(f"Health check failed with {len(errors)} error(s)")
        raise HTTPException(
            status_code=500,
            detail=health_status
        )
    
    logger.info("Health check passed")
    return health_status
