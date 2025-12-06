"""
Sample data generation for Las Vegas area polygons.
Generates random polygons within Las Vegas boundaries for testing Iceberg geo features.
"""
import random
import uuid
import logging
from datetime import datetime
from typing import List, Tuple
from backend.models.polygon import Polygon

logger = logging.getLogger(__name__)


# USA State Centers (lat, lon) - Major US states
US_STATE_CENTERS = {
    "California": (36.7783, -119.4179),
    "Texas": (31.9686, -99.9018),
    "Florida": (27.6648, -81.5158),
    "New York": (43.2994, -74.2179),
    "Pennsylvania": (41.2033, -77.1945),
    "Illinois": (40.6331, -89.3985),
    "Ohio": (40.4173, -82.9071),
    "Georgia": (32.1656, -82.9001),
    "North Carolina": (35.7596, -79.0193),
    "Michigan": (44.3148, -85.6024),
    "New Jersey": (40.0583, -74.4057),
    "Virginia": (37.4316, -78.6569),
    "Washington": (47.7511, -120.7401),
    "Arizona": (34.0489, -111.0937),
    "Massachusetts": (42.4072, -71.3824),
    "Tennessee": (35.5175, -86.5804),
    "Indiana": (40.2672, -86.1349),
    "Missouri": (37.9643, -91.8318),
    "Maryland": (39.0458, -76.6413),
    "Wisconsin": (43.7844, -88.7879),
    "Colorado": (39.5501, -105.7821),
    "Minnesota": (46.7296, -94.6859),
    "South Carolina": (33.8361, -81.1637),
    "Alabama": (32.3182, -86.9023),
    "Louisiana": (30.9843, -91.9623),
    "Kentucky": (37.8393, -84.2700),
    "Oregon": (43.8041, -120.5542),
    "Oklahoma": (35.0078, -97.0929),
    "Connecticut": (41.6032, -73.0877),
    "Utah": (39.3210, -111.0937),
    "Iowa": (41.8780, -93.0977),
    "Nevada": (38.8026, -116.4194),
    "Arkansas": (35.2010, -91.8318),
    "Mississippi": (32.3547, -89.3985),
    "Kansas": (39.0119, -98.4842),
    "New Mexico": (34.5199, -105.8701),
    "Nebraska": (41.4925, -99.9018),
    "West Virginia": (38.5976, -80.4549),
    "Idaho": (44.0682, -114.7420),
    "Hawaii": (19.8968, -155.5828),
    "New Hampshire": (43.1939, -71.5724),
    "Maine": (45.2538, -69.4455),
    "Montana": (46.8797, -110.3626),
    "Rhode Island": (41.5801, -71.4774),
    "Delaware": (38.9108, -75.5277),
    "South Dakota": (43.9695, -99.9018),
    "North Dakota": (47.5515, -101.0020),
    "Alaska": (64.2008, -149.4937),
    "Vermont": (44.5588, -72.5778),
    "Wyoming": (43.0760, -107.2903)
}


def generate_hexagon_coordinates(center_lat: float, center_lon: float, radius: float) -> List[Tuple[float, float]]:
    """
    Generate coordinates for a regular hexagon with latitude correction.
    
    Args:
        center_lat: Latitude of center point
        center_lon: Longitude of center point
        radius: Radius in degrees
        
    Returns:
        List of (longitude, latitude) coordinate pairs forming a closed hexagon
    """
    import math
    
    coordinates = []
    
    # Correct for latitude distortion (longitude degrees are smaller at higher latitudes)
    # At latitude, 1 degree longitude = cos(latitude) * 111km
    lat_correction = 1.0 / math.cos(math.radians(center_lat))
    
    # Generate 6 points for hexagon (60 degrees apart, starting from 0 degrees = East)
    for i in range(6):
        angle = math.radians(60 * i)
        
        # Calculate point using proper trigonometry with latitude correction
        lon = center_lon + (radius * lat_correction) * math.cos(angle)
        lat = center_lat + radius * math.sin(angle)
        
        coordinates.append((lon, lat))
    
    # Close the polygon
    coordinates.append(coordinates[0])
    
    return coordinates





def generate_las_vegas_polygons(count: int = 255) -> List[Polygon]:
    """
    Generate 5 non-overlapping 10km hexagonal polygons per US state + Las Vegas.
    
    This function generates 5 hexagonal polygons per US state 
    (50 states = 250 polygons) + 5 for Las Vegas = 255 polygons total
    for testing Iceberg's geo features.
    
    Args:
        count: Number of polygons to generate (default: 255 for 50 states x 5 + Las Vegas x 5)
        
    Returns:
        List of Polygon objects
    """
    logger.info(f"Starting generation of 5 hexagonal polygons per US state (10km each)")
    
    polygons = []
    state_list = list(US_STATE_CENTERS.items())
    
    # Radius for 10km hexagon (0.045 degrees ≈ 5km radius)
    hex_radius = 0.045
    
    # Offsets for 5 non-overlapping hexagons per state
    # Arranged in a cross pattern with sufficient spacing (0.15 degrees ≈ 17km)
    offsets = [
        (0.0, 0.0),        # Center
        (0.0, 0.15),       # North
        (0.0, -0.15),      # South
        (0.15, 0.0),       # East
        (-0.15, 0.0)       # West
    ]
    
    # Generate 5 hexagons per state
    for state_name, (center_lat, center_lon) in state_list:
        for offset_idx, (offset_lat, offset_lon) in enumerate(offsets):
            # Calculate actual center with offset
            actual_lat = center_lat + offset_lat
            actual_lon = center_lon + offset_lon
            
            # Generate hexagon coordinates
            coordinates = generate_hexagon_coordinates(actual_lat, actual_lon, hex_radius)
            
            # Create polygon object
            polygon = Polygon(
                id=str(uuid.uuid4()),
                name=f"{state_name} #{offset_idx + 1}",
                coordinates=coordinates,
                data_type="geometry",
                created_at=datetime.utcnow()
            )
            
            polygons.append(polygon)
        
        logger.debug(f"Generated 5 hexagonal polygons for {state_name}")
    
    # Add 5 additional hexagons for Las Vegas center
    las_vegas_center = (36.1699, -115.1398)  # Las Vegas coordinates
    for offset_idx, (offset_lat, offset_lon) in enumerate(offsets):
        actual_lat = las_vegas_center[0] + offset_lat
        actual_lon = las_vegas_center[1] + offset_lon
        
        coordinates = generate_hexagon_coordinates(actual_lat, actual_lon, hex_radius)
        
        polygon = Polygon(
            id=str(uuid.uuid4()),
            name=f"Las Vegas #{offset_idx + 1}",
            coordinates=coordinates,
            data_type="geometry",
            created_at=datetime.utcnow()
        )
        
        polygons.append(polygon)
    
    logger.info(f"Generated 5 hexagonal polygons for Las Vegas")
    logger.info(f"Successfully generated {len(polygons)} hexagonal polygons (10km each)")
    return polygons[:count]  # Return up to count polygons
