"""
Polygon data model for representing geographic polygons.
"""
from dataclasses import dataclass
from typing import List, Tuple
from datetime import datetime


@dataclass
class Polygon:
    """
    Represents a geographic polygon with coordinates and metadata.
    
    Attributes:
        id: Unique identifier for the polygon
        name: Optional name for the polygon
        coordinates: List of (longitude, latitude) coordinate pairs
        data_type: Type of data - "geometry" or "geography"
        created_at: Timestamp when the polygon was created
    """
    id: str
    name: str
    coordinates: List[Tuple[float, float]]  # [(lon, lat), ...]
    data_type: str  # "geometry" or "geography"
    created_at: datetime
    
    def to_geojson(self) -> dict:
        """
        Convert polygon to GeoJSON format for frontend rendering.
        
        GeoJSON format is widely supported by mapping libraries like Leaflet.js
        and provides a standard way to represent geographic features.
        
        Returns:
            dict: GeoJSON Feature object with polygon geometry
        """
        return {
            "type": "Feature",
            "properties": {
                "id": self.id,
                "name": self.name,
                "data_type": self.data_type,
                "coordinate_count": len(self.coordinates)
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [self.coordinates]
            }
        }
