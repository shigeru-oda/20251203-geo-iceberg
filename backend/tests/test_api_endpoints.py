"""
Basic API endpoint tests.
Tests that endpoints are properly configured and return expected response formats.
"""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_api_root():
    """Test API root endpoint returns basic information."""
    print("Testing API root endpoint...")
    
    response = client.get("/api")
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    data = response.json()
    assert "name" in data, "Response missing 'name' field"
    assert "version" in data, "Response missing 'version' field"
    assert "endpoints" in data, "Response missing 'endpoints' field"
    
    print("✓ API root endpoint works")


def test_health_endpoint_structure():
    """Test health endpoint returns expected structure (may fail if Iceberg not available)."""
    print("Testing health endpoint structure...")
    
    response = client.get("/api/health")
    
    # Health endpoint may return 500 if Iceberg is not available, but should still have structure
    assert response.status_code in [200, 500], \
        f"Expected 200 or 500, got {response.status_code}"
    
    data = response.json()
    
    if response.status_code == 200:
        assert "status" in data, "Response missing 'status' field"
        assert "web_server" in data, "Response missing 'web_server' field"
        assert "iceberg_connection" in data, "Response missing 'iceberg_connection' field"
        assert "tables" in data, "Response missing 'tables' field"
        print("✓ Health endpoint works (system healthy)")
    else:
        # Error response should have error format
        assert "error" in data or "detail" in data, "Error response missing error information"
        print("⚠ Health endpoint returns error (Iceberg not available, but structure is correct)")


def test_polygon_endpoints_exist():
    """Test that polygon endpoints exist (may fail if no data available)."""
    print("Testing polygon endpoints exist...")
    
    # Test geometry endpoint
    response = client.get("/api/polygons/geometry")
    # Should return 200 with data or 500 if Iceberg not available
    assert response.status_code in [200, 500], \
        f"Geometry endpoint: Expected 200 or 500, got {response.status_code}"
    
    if response.status_code == 200:
        data = response.json()
        assert "polygons" in data, "Geometry response missing 'polygons' field"
        print("✓ Geometry endpoint works")
    else:
        print("⚠ Geometry endpoint returns error (Iceberg not available)")
    
    # Test geography endpoint
    response = client.get("/api/polygons/geography")
    assert response.status_code in [200, 500], \
        f"Geography endpoint: Expected 200 or 500, got {response.status_code}"
    
    if response.status_code == 200:
        data = response.json()
        assert "polygons" in data, "Geography response missing 'polygons' field"
        print("✓ Geography endpoint works")
    else:
        print("⚠ Geography endpoint returns error (Iceberg not available)")


def test_error_response_format():
    """Test that error responses have consistent format."""
    print("Testing error response format...")
    
    # Request a non-existent endpoint
    response = client.get("/api/nonexistent")
    
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"
    
    data = response.json()
    assert "error" in data, "Error response missing 'error' field"
    assert "message" in data, "Error response missing 'message' field"
    assert "details" in data, "Error response missing 'details' field"
    
    print("✓ Error response format is consistent")


def test_cors_headers():
    """Test that CORS headers are properly configured."""
    print("Testing CORS headers...")
    
    response = client.options("/api/health")
    
    # CORS headers should be present
    headers = response.headers
    assert "access-control-allow-origin" in headers, "Missing CORS allow-origin header"
    
    print("✓ CORS headers are configured")


def main():
    """Run all tests."""
    print("=" * 70)
    print("API Endpoint Tests")
    print("=" * 70)
    print()
    
    tests = [
        test_api_root,
        test_health_endpoint_structure,
        test_polygon_endpoints_exist,
        test_error_response_format,
        test_cors_headers,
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
