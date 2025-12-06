"""
Polygon API endpoints for retrieving geometry and geography data.
"""
import logging
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException
from backend.repositories.iceberg_repository import IcebergRepository

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/polygons", tags=["polygons"])


@router.get("/geometry")
async def get_geometry_polygons() -> Dict[str, List[Dict[str, Any]]]:
    """
    Retrieve all polygons from the Geometry table.
    
    Returns GeoJSON format compatible with Leaflet.js and other mapping libraries.
    
    Returns:
        dict: Response containing list of polygons in GeoJSON format
        
    Raises:
        HTTPException: If retrieval fails
    """
    try:
        logger.info("Fetching polygons from Geometry table")
        repository = IcebergRepository()
        polygons = repository.get_all_polygons(table_type="geometry")
        
        # Convert to GeoJSON format
        geojson_polygons = [polygon.to_geojson() for polygon in polygons]
        
        logger.info(f"Successfully retrieved {len(geojson_polygons)} geometry polygons")
        return {"polygons": geojson_polygons}
        
    except Exception as e:
        logger.error(f"Failed to retrieve geometry polygons: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve geometry polygons: {str(e)}"
        )


@router.get("/geography")
async def get_geography_polygons() -> Dict[str, List[Dict[str, Any]]]:
    """
    Retrieve all polygons from the Geography table.
    
    Returns GeoJSON format compatible with Leaflet.js and other mapping libraries.
    
    Returns:
        dict: Response containing list of polygons in GeoJSON format
        
    Raises:
        HTTPException: If retrieval fails
    """
    try:
        logger.info("Fetching polygons from Geography table")
        repository = IcebergRepository()
        polygons = repository.get_all_polygons(table_type="geography")
        
        # Convert to GeoJSON format
        geojson_polygons = [polygon.to_geojson() for polygon in polygons]
        
        logger.info(f"Successfully retrieved {len(geojson_polygons)} geography polygons")
        return {"polygons": geojson_polygons}
        
    except Exception as e:
        logger.error(f"Failed to retrieve geography polygons: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve geography polygons: {str(e)}"
        )
