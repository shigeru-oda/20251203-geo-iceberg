"""
Unit tests for data layer functionality.
Tests core data models, coordinate validation, and data generation.
"""
import pytest
from datetime import datetime
from backend.models.polygon import Polygon
from backend.services.data_generator import (
    generate_random_coordinate,
    generate_polygon_coordinates,
    generate_las_vegas_polygon,
    generate_las_vegas_polygons,
    LAS_VEGAS_BOUNDS
)
from backend.repositories.iceberg_repository import (
    coordinates_to_wkb,
    wkb_to_coordinates,
    IcebergRepository
)


class TestPolygonModel:
    """Test Polygon data model."""
    
    def test_polygon_creation(self):
        """Test basic polygon creation."""
        coords = [(-115.1, 36.1), (-115.0, 36.1), (-115.0, 36.2), (-115.1, 36.2), (-115.1, 36.1)]
        polygon = Polygon(
            id="test-1",
            name="Test Polygon",
            coordinates=coords,
            data_type="geometry",
            created_at=datetime.utcnow()
        )
        
        assert polygon.id == "test-1"
        assert polygon.name == "Test Polygon"
        assert len(polygon.coordinates) == 5
        assert polygon.data_type == "geometry"
    
    def test_polygon_to_geojson(self):
        """Test polygon conversion to GeoJSON format."""
        coords = [(-115.1, 36.1), (-115.0, 36.1), (-115.0, 36.2), (-115.1, 36.2), (-115.1, 36.1)]
        polygon = Polygon(
            id="test-1",
            name="Test Polygon",
            coordinates=coords,
            data_type="geometry",
            created_at=datetime.utcnow()
        )
        
        geojson = polygon.to_geojson()
        
        assert geojson["type"] == "Feature"
        assert geojson["geometry"]["type"] == "Polygon"
        assert geojson["properties"]["id"] == "test-1"
        assert geojson["properties"]["data_type"] == "geometry"
        assert geojson["properties"]["coordinate_count"] == 5
        assert geojson["geometry"]["coordinates"] == [coords]


class TestDataGenerator:
    """Test data generation functions."""
    
    def test_generate_random_coordinate_within_bounds(self):
        """Test that generated coordinates are within Las Vegas bounds."""
        for _ in range(100):
            lon, lat = generate_random_coordinate()
            
            assert LAS_VEGAS_BOUNDS["west"] <= lon <= LAS_VEGAS_BOUNDS["east"]
            assert LAS_VEGAS_BOUNDS["south"] <= lat <= LAS_VEGAS_BOUNDS["north"]
    
    def test_generate_polygon_coordinates_count(self):
        """Test that generated polygons have correct number of points."""
        for num_points in range(4, 11):
            coords = generate_polygon_coordinates(num_points)
            
            # Should have num_points + 1 (closed polygon)
            assert len(coords) == num_points + 1
            
            # First and last points should be the same (closed polygon)
            assert coords[0] == coords[-1]
    
    def test_generate_polygon_coordinates_within_bounds(self):
        """Test that all generated polygon coordinates are within bounds."""
        for _ in range(10):
            num_points = 5
            coords = generate_polygon_coordinates(num_points)
            
            for lon, lat in coords:
                assert LAS_VEGAS_BOUNDS["west"] <= lon <= LAS_VEGAS_BOUNDS["east"]
                assert LAS_VEGAS_BOUNDS["south"] <= lat <= LAS_VEGAS_BOUNDS["north"]
    
    def test_generate_las_vegas_polygon(self):
        """Test single polygon generation."""
        polygon = generate_las_vegas_polygon("geometry")
        
        assert polygon.id is not None
        assert polygon.name is not None
        assert polygon.data_type == "geometry"
        assert 5 <= len(polygon.coordinates) <= 11  # 4-10 points + closing point
        
        # Verify coordinates are within bounds
        for lon, lat in polygon.coordinates:
            assert LAS_VEGAS_BOUNDS["west"] <= lon <= LAS_VEGAS_BOUNDS["east"]
            assert LAS_VEGAS_BOUNDS["south"] <= lat <= LAS_VEGAS_BOUNDS["north"]
    
    def test_generate_las_vegas_polygons_count(self):
        """Test multiple polygon generation."""
        count = 50
        polygons = generate_las_vegas_polygons(count)
        
        assert len(polygons) == count
        
        # Verify each polygon
        for polygon in polygons:
            assert polygon.id is not None
            assert 5 <= len(polygon.coordinates) <= 11


class TestWKBConversion:
    """Test WKB (Well-Known Binary) conversion functions."""
    
    def test_wkb_round_trip_simple(self):
        """Test WKB encoding and decoding round trip with simple coordinates."""
        original_coords = [
            (-115.1, 36.1),
            (-115.0, 36.1),
            (-115.0, 36.2),
            (-115.1, 36.2),
            (-115.1, 36.1)
        ]
        
        # Convert to WKB and back
        wkb = coordinates_to_wkb(original_coords)
        decoded_coords = wkb_to_coordinates(wkb)
        
        # Verify round trip
        assert len(decoded_coords) == len(original_coords)
        
        for original, decoded in zip(original_coords, decoded_coords):
            assert abs(original[0] - decoded[0]) < 1e-10  # longitude
            assert abs(original[1] - decoded[1]) < 1e-10  # latitude
    
    def test_wkb_round_trip_complex(self):
        """Test WKB round trip with more complex polygon."""
        polygon = generate_las_vegas_polygon()
        original_coords = polygon.coordinates
        
        # Convert to WKB and back
        wkb = coordinates_to_wkb(original_coords)
        decoded_coords = wkb_to_coordinates(wkb)
        
        # Verify round trip
        assert len(decoded_coords) == len(original_coords)
        
        for original, decoded in zip(original_coords, decoded_coords):
            assert abs(original[0] - decoded[0]) < 1e-10
            assert abs(original[1] - decoded[1]) < 1e-10


class TestCoordinateValidation:
    """Test coordinate validation logic."""
    
    def test_validate_valid_coordinates(self):
        """Test validation accepts valid coordinates."""
        repo = IcebergRepository()
        
        valid_coords = [
            (-115.1, 36.1),
            (-115.0, 36.1),
            (-115.0, 36.2),
            (-115.1, 36.2)
        ]
        
        assert repo._validate_coordinates(valid_coords) is True
    
    def test_validate_invalid_longitude(self):
        """Test validation rejects invalid longitude."""
        repo = IcebergRepository()
        
        invalid_coords = [
            (-181.0, 36.1),  # Invalid longitude
            (-115.0, 36.1),
            (-115.0, 36.2)
        ]
        
        assert repo._validate_coordinates(invalid_coords) is False
        
        invalid_coords2 = [
            (181.0, 36.1),  # Invalid longitude
            (-115.0, 36.1),
            (-115.0, 36.2)
        ]
        
        assert repo._validate_coordinates(invalid_coords2) is False
    
    def test_validate_invalid_latitude(self):
        """Test validation rejects invalid latitude."""
        repo = IcebergRepository()
        
        invalid_coords = [
            (-115.1, -91.0),  # Invalid latitude
            (-115.0, 36.1),
            (-115.0, 36.2)
        ]
        
        assert repo._validate_coordinates(invalid_coords) is False
        
        invalid_coords2 = [
            (-115.1, 91.0),  # Invalid latitude
            (-115.0, 36.1),
            (-115.0, 36.2)
        ]
        
        assert repo._validate_coordinates(invalid_coords2) is False
    
    def test_validate_boundary_coordinates(self):
        """Test validation accepts boundary values."""
        repo = IcebergRepository()
        
        boundary_coords = [
            (-180.0, -90.0),  # Min values
            (180.0, 90.0),    # Max values
            (0.0, 0.0)        # Zero values
        ]
        
        assert repo._validate_coordinates(boundary_coords) is True
