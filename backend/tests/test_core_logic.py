"""
Core logic tests that don't require Iceberg connection.
Tests data models, WKB conversion, and data generation.
"""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from datetime import datetime
from backend.models.polygon import Polygon
from backend.services.data_generator import (
    generate_random_coordinate,
    generate_polygon_coordinates,
    generate_las_vegas_polygon,
    generate_las_vegas_polygons,
    LAS_VEGAS_BOUNDS
)


def test_polygon_model():
    """Test Polygon data model."""
    print("Testing Polygon model...")
    
    coords = [(-115.1, 36.1), (-115.0, 36.1), (-115.0, 36.2), (-115.1, 36.2), (-115.1, 36.1)]
    polygon = Polygon(
        id="test-1",
        name="Test Polygon",
        coordinates=coords,
        data_type="geometry",
        created_at=datetime.utcnow()
    )
    
    assert polygon.id == "test-1", "Polygon ID mismatch"
    assert polygon.name == "Test Polygon", "Polygon name mismatch"
    assert len(polygon.coordinates) == 5, "Polygon coordinate count mismatch"
    assert polygon.data_type == "geometry", "Polygon data type mismatch"
    
    print("✓ Polygon model creation works")


def test_polygon_to_geojson():
    """Test polygon conversion to GeoJSON format."""
    print("Testing Polygon to GeoJSON conversion...")
    
    coords = [(-115.1, 36.1), (-115.0, 36.1), (-115.0, 36.2), (-115.1, 36.2), (-115.1, 36.1)]
    polygon = Polygon(
        id="test-1",
        name="Test Polygon",
        coordinates=coords,
        data_type="geometry",
        created_at=datetime.utcnow()
    )
    
    geojson = polygon.to_geojson()
    
    assert geojson["type"] == "Feature", "GeoJSON type mismatch"
    assert geojson["geometry"]["type"] == "Polygon", "GeoJSON geometry type mismatch"
    assert geojson["properties"]["id"] == "test-1", "GeoJSON ID mismatch"
    assert geojson["properties"]["data_type"] == "geometry", "GeoJSON data type mismatch"
    assert geojson["properties"]["coordinate_count"] == 5, "GeoJSON coordinate count mismatch"
    assert geojson["geometry"]["coordinates"] == [coords], "GeoJSON coordinates mismatch"
    
    print("✓ Polygon to GeoJSON conversion works")


def test_generate_random_coordinate():
    """Test that generated coordinates are within Las Vegas bounds."""
    print("Testing random coordinate generation...")
    
    for _ in range(100):
        lon, lat = generate_random_coordinate()
        
        assert LAS_VEGAS_BOUNDS["west"] <= lon <= LAS_VEGAS_BOUNDS["east"], \
            f"Longitude {lon} out of bounds"
        assert LAS_VEGAS_BOUNDS["south"] <= lat <= LAS_VEGAS_BOUNDS["north"], \
            f"Latitude {lat} out of bounds"
    
    print("✓ Random coordinate generation works (100 samples within bounds)")


def test_generate_polygon_coordinates():
    """Test that generated polygons have correct number of points."""
    print("Testing polygon coordinate generation...")
    
    for num_points in range(4, 11):
        coords = generate_polygon_coordinates(num_points)
        
        # Should have num_points + 1 (closed polygon)
        assert len(coords) == num_points + 1, \
            f"Expected {num_points + 1} coordinates, got {len(coords)}"
        
        # First and last points should be the same (closed polygon)
        assert coords[0] == coords[-1], "Polygon is not closed"
        
        # All coordinates should be within bounds
        for lon, lat in coords:
            assert LAS_VEGAS_BOUNDS["west"] <= lon <= LAS_VEGAS_BOUNDS["east"], \
                f"Longitude {lon} out of bounds"
            assert LAS_VEGAS_BOUNDS["south"] <= lat <= LAS_VEGAS_BOUNDS["north"], \
                f"Latitude {lat} out of bounds"
    
    print("✓ Polygon coordinate generation works (4-10 points, all closed and within bounds)")


def test_generate_las_vegas_polygon():
    """Test single polygon generation."""
    print("Testing Las Vegas polygon generation...")
    
    polygon = generate_las_vegas_polygon("geometry")
    
    assert polygon.id is not None, "Polygon ID is None"
    assert polygon.name is not None, "Polygon name is None"
    assert polygon.data_type == "geometry", "Polygon data type mismatch"
    assert 5 <= len(polygon.coordinates) <= 11, \
        f"Polygon has {len(polygon.coordinates)} coordinates, expected 5-11"
    
    # Verify coordinates are within bounds
    for lon, lat in polygon.coordinates:
        assert LAS_VEGAS_BOUNDS["west"] <= lon <= LAS_VEGAS_BOUNDS["east"], \
            f"Longitude {lon} out of bounds"
        assert LAS_VEGAS_BOUNDS["south"] <= lat <= LAS_VEGAS_BOUNDS["north"], \
            f"Latitude {lat} out of bounds"
    
    print("✓ Las Vegas polygon generation works")


def test_generate_multiple_polygons():
    """Test multiple polygon generation."""
    print("Testing multiple polygon generation...")
    
    count = 50
    polygons = generate_las_vegas_polygons(count)
    
    assert len(polygons) == count, f"Expected {count} polygons, got {len(polygons)}"
    
    # Verify each polygon
    for i, polygon in enumerate(polygons):
        assert polygon.id is not None, f"Polygon {i} has no ID"
        assert 5 <= len(polygon.coordinates) <= 11, \
            f"Polygon {i} has {len(polygon.coordinates)} coordinates, expected 5-11"
    
    print(f"✓ Multiple polygon generation works ({count} polygons)")


def test_wkb_conversion():
    """Test WKB encoding and decoding."""
    print("Testing WKB conversion...")
    
    try:
        from backend.repositories.iceberg_repository import (
            coordinates_to_wkb,
            wkb_to_coordinates
        )
        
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
        assert len(decoded_coords) == len(original_coords), "Coordinate count mismatch after round trip"
        
        for original, decoded in zip(original_coords, decoded_coords):
            assert abs(original[0] - decoded[0]) < 1e-10, "Longitude mismatch after round trip"
            assert abs(original[1] - decoded[1]) < 1e-10, "Latitude mismatch after round trip"
        
        print("✓ WKB conversion round trip works")
        
    except ImportError as e:
        print(f"⚠ Skipping WKB conversion test (requires pyiceberg): {e}")


def test_coordinate_validation():
    """Test coordinate validation logic."""
    print("Testing coordinate validation...")
    
    try:
        from backend.repositories.iceberg_repository import IcebergRepository
        
        # This will fail if catalog connection is required, but we can test the validation method
        # by creating a mock or testing it separately
        print("⚠ Coordinate validation test requires Iceberg connection (skipped)")
        
    except ImportError as e:
        print(f"⚠ Skipping coordinate validation test (requires pyiceberg): {e}")


def main():
    """Run all tests."""
    print("=" * 70)
    print("Data Layer Functionality Verification")
    print("=" * 70)
    print()
    
    tests = [
        test_polygon_model,
        test_polygon_to_geojson,
        test_generate_random_coordinate,
        test_generate_polygon_coordinates,
        test_generate_las_vegas_polygon,
        test_generate_multiple_polygons,
        test_wkb_conversion,
        test_coordinate_validation,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
            print()
        except AssertionError as e:
            print(f"✗ Test failed: {e}")
            failed += 1
            print()
        except Exception as e:
            print(f"✗ Test error: {e}")
            failed += 1
            print()
    
    print("=" * 70)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 70)
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
