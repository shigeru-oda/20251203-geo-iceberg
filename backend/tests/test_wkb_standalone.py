"""
Standalone test for WKB conversion without Iceberg catalog dependency.
"""
import sys
import os
import struct

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))


def coordinates_to_wkb(coordinates):
    """
    Convert polygon coordinates to WKB (Well-Known Binary) format.
    (Copied from iceberg_repository.py for standalone testing)
    """
    # Start with byte order (little-endian)
    wkb = struct.pack('<B', 1)
    
    # WKB type for Polygon
    wkb += struct.pack('<I', 3)
    
    # Number of rings (1 for simple polygon)
    wkb += struct.pack('<I', 1)
    
    # Number of points
    wkb += struct.pack('<I', len(coordinates))
    
    # Add each coordinate point
    for lon, lat in coordinates:
        wkb += struct.pack('<d', lon)  # x coordinate (longitude)
        wkb += struct.pack('<d', lat)  # y coordinate (latitude)
    
    return wkb


def wkb_to_coordinates(wkb):
    """
    Convert WKB (Well-Known Binary) format back to coordinates.
    (Copied from iceberg_repository.py for standalone testing)
    """
    offset = 0
    
    # Read byte order
    byte_order = struct.unpack_from('<B', wkb, offset)[0]
    offset += 1
    
    # Read WKB type
    wkb_type = struct.unpack_from('<I', wkb, offset)[0]
    offset += 4
    
    # Read number of rings
    num_rings = struct.unpack_from('<I', wkb, offset)[0]
    offset += 4
    
    # Read number of points
    num_points = struct.unpack_from('<I', wkb, offset)[0]
    offset += 4
    
    # Read coordinates
    coordinates = []
    for _ in range(num_points):
        lon = struct.unpack_from('<d', wkb, offset)[0]
        offset += 8
        lat = struct.unpack_from('<d', wkb, offset)[0]
        offset += 8
        coordinates.append((lon, lat))
    
    return coordinates


def validate_coordinates(coordinates):
    """
    Validate that coordinates are in valid longitude-latitude format.
    (Copied from iceberg_repository.py for standalone testing)
    """
    for lon, lat in coordinates:
        # Longitude must be between -180 and 180
        if lon < -180 or lon > 180:
            return False
        # Latitude must be between -90 and 90
        if lat < -90 or lat > 90:
            return False
    return True


def test_wkb_round_trip_simple():
    """Test WKB encoding and decoding round trip with simple coordinates."""
    print("Testing WKB round trip with simple coordinates...")
    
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
    assert len(decoded_coords) == len(original_coords), "Coordinate count mismatch"
    
    for original, decoded in zip(original_coords, decoded_coords):
        assert abs(original[0] - decoded[0]) < 1e-10, "Longitude mismatch"
        assert abs(original[1] - decoded[1]) < 1e-10, "Latitude mismatch"
    
    print("✓ WKB round trip works with simple coordinates")


def test_wkb_round_trip_complex():
    """Test WKB round trip with more complex polygon."""
    print("Testing WKB round trip with complex polygon...")
    
    from backend.services.data_generator import generate_las_vegas_polygon
    
    polygon = generate_las_vegas_polygon()
    original_coords = polygon.coordinates
    
    # Convert to WKB and back
    wkb = coordinates_to_wkb(original_coords)
    decoded_coords = wkb_to_coordinates(wkb)
    
    # Verify round trip
    assert len(decoded_coords) == len(original_coords), "Coordinate count mismatch"
    
    for original, decoded in zip(original_coords, decoded_coords):
        assert abs(original[0] - decoded[0]) < 1e-10, "Longitude mismatch"
        assert abs(original[1] - decoded[1]) < 1e-10, "Latitude mismatch"
    
    print("✓ WKB round trip works with complex polygon")


def test_validate_valid_coordinates():
    """Test validation accepts valid coordinates."""
    print("Testing coordinate validation with valid coordinates...")
    
    valid_coords = [
        (-115.1, 36.1),
        (-115.0, 36.1),
        (-115.0, 36.2),
        (-115.1, 36.2)
    ]
    
    assert validate_coordinates(valid_coords) is True, "Valid coordinates rejected"
    
    print("✓ Valid coordinates accepted")


def test_validate_invalid_longitude():
    """Test validation rejects invalid longitude."""
    print("Testing coordinate validation with invalid longitude...")
    
    invalid_coords = [
        (-181.0, 36.1),  # Invalid longitude
        (-115.0, 36.1),
        (-115.0, 36.2)
    ]
    
    assert validate_coordinates(invalid_coords) is False, "Invalid longitude accepted"
    
    invalid_coords2 = [
        (181.0, 36.1),  # Invalid longitude
        (-115.0, 36.1),
        (-115.0, 36.2)
    ]
    
    assert validate_coordinates(invalid_coords2) is False, "Invalid longitude accepted"
    
    print("✓ Invalid longitude rejected")


def test_validate_invalid_latitude():
    """Test validation rejects invalid latitude."""
    print("Testing coordinate validation with invalid latitude...")
    
    invalid_coords = [
        (-115.1, -91.0),  # Invalid latitude
        (-115.0, 36.1),
        (-115.0, 36.2)
    ]
    
    assert validate_coordinates(invalid_coords) is False, "Invalid latitude accepted"
    
    invalid_coords2 = [
        (-115.1, 91.0),  # Invalid latitude
        (-115.0, 36.1),
        (-115.0, 36.2)
    ]
    
    assert validate_coordinates(invalid_coords2) is False, "Invalid latitude accepted"
    
    print("✓ Invalid latitude rejected")


def test_validate_boundary_coordinates():
    """Test validation accepts boundary values."""
    print("Testing coordinate validation with boundary values...")
    
    boundary_coords = [
        (-180.0, -90.0),  # Min values
        (180.0, 90.0),    # Max values
        (0.0, 0.0)        # Zero values
    ]
    
    assert validate_coordinates(boundary_coords) is True, "Boundary coordinates rejected"
    
    print("✓ Boundary coordinates accepted")


def main():
    """Run all tests."""
    print("=" * 70)
    print("WKB Conversion and Coordinate Validation Tests")
    print("=" * 70)
    print()
    
    tests = [
        test_wkb_round_trip_simple,
        test_wkb_round_trip_complex,
        test_validate_valid_coordinates,
        test_validate_invalid_longitude,
        test_validate_invalid_latitude,
        test_validate_boundary_coordinates,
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
