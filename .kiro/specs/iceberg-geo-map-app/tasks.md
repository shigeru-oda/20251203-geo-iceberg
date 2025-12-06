# Implementation Plan

- [x] 1. Set up project structure and Docker environment
  - Create directory structure for backend, frontend, and configuration files
  - Write Dockerfile for the web application container
  - Write docker-compose.yml with MinIO, init, and web-app services
  - Create .env file template for environment variables
  - _Requirements: 3.1, 3.2, 3.4_

- [x] 2. Implement Iceberg table initialization
  - [x] 2.1 Create Iceberg catalog configuration
    - Write Python code to configure PyIceberg catalog with MinIO backend
    - Implement connection utilities with retry logic
    - _Requirements: 1.1, 3.2_
  
  - [x] 2.2 Define table schemas for Geometry and Geography
    - Create schema definitions using PyIceberg Schema API
    - Define Geometry table with GeometryType field
    - Define Geography table with GeographyType field
    - _Requirements: 1.1, 1.5_
  
  - [x] 2.3 Implement table creation logic
    - Write initialization script to create both tables if they don't exist
    - Add error handling for table creation failures
    - _Requirements: 1.1_
  
  - [ ]* 2.4 Write property test for table initialization
    - **Property: Configuration from environment**
    - **Validates: Requirements 3.5**

- [x] 3. Implement sample data generation
  - [x] 3.1 Create polygon data model
    - Define Polygon dataclass with id, name, coordinates, data_type, created_at
    - Implement to_geojson() method for frontend compatibility
    - _Requirements: 5.1_
  
  - [x] 3.2 Implement Las Vegas area polygon generator
    - Write function to generate random polygons within Las Vegas bounds
    - Ensure each polygon has 4-10 coordinate points
    - Generate at least 1000 polygons
    - _Requirements: 5.2, 5.3, 5.4_
  
  - [ ]* 3.3 Write property test for polygon coordinate count
    - **Property 6: Generated polygon coordinate count**
    - **Validates: Requirements 5.3**
  
  - [ ]* 3.4 Write property test for coordinates within bounds
    - **Property 7: Generated coordinates within bounds**
    - **Validates: Requirements 5.4**
  
  - [x] 3.5 Implement batch data insertion
    - Write function to insert polygons in batches of 100 records
    - Store identical data to both Geometry and Geography tables
    - Use PyIceberg's schema_to_pyarrow() to convert Iceberg schema to PyArrow schema
    - Convert polygon coordinates to WKB (Well-Known Binary) format for storage
    - _Requirements: 5.5, 5.6_
  
  - [ ]* 3.6 Write property test for data consistency across tables
    - **Property 8: Data consistency across tables**
    - **Validates: Requirements 5.5**

- [x] 4. Implement data repository layer
  - [x] 4.1 Create Iceberg repository interface
    - Write IcebergRepository class with methods for querying polygons
    - Implement get_all_polygons() for Geometry table
    - Implement get_all_polygons() for Geography table
    - Add coordinate validation logic
    - _Requirements: 1.3, 1.4_
  
  - [ ]* 4.2 Write property test for coordinate validation
    - **Property 2: Coordinate validation**
    - **Validates: Requirements 1.4**
  
  - [ ]* 4.3 Write property test for data persistence round trip
    - **Property 1: Data persistence round trip**
    - **Validates: Requirements 1.2, 1.3**

- [x] 5. Checkpoint - Verify data layer functionality
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement FastAPI backend
  - [x] 6.1 Create FastAPI application structure
    - Write main.py with FastAPI app initialization
    - Configure CORS middleware for frontend access
    - Set up static file serving for frontend
    - _Requirements: 3.3_
  
  - [x] 6.2 Implement polygon API endpoints
    - Create GET /api/polygons/geometry endpoint
    - Create GET /api/polygons/geography endpoint
    - Return polygons in GeoJSON format
    - _Requirements: 1.3, 2.3_
  
  - [x] 6.3 Implement health check endpoint
    - Create GET /api/health endpoint
    - Check web server status
    - Verify Iceberg backend connectivity
    - Return status for both Geometry and Geography tables
    - _Requirements: 6.1, 6.2, 6.3_
  
  - [x] 6.4 Implement error handling middleware
    - Add global exception handler for API errors
    - Return appropriate HTTP status codes for different error types
    - Include error details in response body
    - _Requirements: 6.4, 6.5_
  
  - [ ]* 6.5 Write property test for error response format
    - **Property 9: Error response format**
    - **Validates: Requirements 6.4, 6.5**
  
  - [ ]* 6.6 Write unit tests for API endpoints
    - Test health endpoint returns 200 status
    - Test polygon endpoints return valid GeoJSON
    - Test error responses for invalid requests

- [x] 7. Implement frontend web interface
  - [x] 7.1 Create HTML structure with split view layout
    - Write index.html with two side-by-side map containers
    - Add labels for "Geometry" and "Geography" maps
    - Create polygon information display panel
    - _Requirements: 2.1, 2.2_
  
  - [x] 7.2 Implement map initialization with Leaflet.js
    - Initialize two Leaflet map instances
    - Center both maps on Las Vegas coordinates
    - Configure zoom levels and tile layers
    - Enable pan and zoom interactions
    - _Requirements: 2.5, 2.6_
  
  - [x] 7.3 Implement API client for backend communication
    - Write fetchPolygons() function for geometry data
    - Write fetchPolygons() function for geography data
    - Handle API errors gracefully
    - _Requirements: 2.3_
  
  - [x] 7.4 Implement polygon rendering on maps
    - Write renderPolygons() function using Leaflet
    - Render polygons with visible boundaries and fill colors
    - Use different colors for Geometry vs Geography maps
    - _Requirements: 2.3, 2.4_
  
  - [ ]* 7.5 Write property test for polygon rendering completeness
    - **Property 3: Polygon rendering completeness**
    - **Validates: Requirements 2.3, 2.4**
  
  - [x] 7.6 Implement polygon click interaction
    - Add click event listeners to polygons
    - Display polygon information (ID, data type, coordinate count)
    - Handle overlapping polygon selection
    - Clear information when clicking outside polygons
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_
  
  - [ ]* 7.7 Write property test for polygon information display
    - **Property 5: Polygon information display completeness**
    - **Validates: Requirements 4.2, 4.3, 4.4**

- [x] 8. Create initialization script
  - [x] 8.1 Write startup script for Docker container
    - Create init script that runs table setup
    - Generate and load sample data on first run
    - Check if data already exists to avoid duplication
    - _Requirements: 5.1, 5.7_
  
  - [x] 8.2 Configure Docker entrypoint
    - Set up entrypoint script to run initialization then start web server
    - Add health check configuration in docker-compose.yml
    - _Requirements: 3.2, 3.3_

- [-] 9. Add logging and monitoring
  - [x] 9.1 Configure application logging
    - Set up Python logging with configurable log levels
    - Log Iceberg operations (table creation, data insertion, queries)
    - Log API requests and responses
    - _Requirements: 6.1_
  
  - [ ]* 9.2 Write unit tests for logging functionality
    - Test that errors are properly logged
    - Test log level configuration from environment

- [x] 10. Create documentation
  - [x] 10.1 Write README.md
    - Document system architecture and components
    - Provide Docker setup and run instructions
    - Explain how to access the web interface
    - List environment variables and configuration options
    - _Requirements: 3.1, 3.4_
  
  - [x] 10.2 Add code comments and docstrings
    - Document all public functions and classes
    - Add inline comments for complex logic
    - Include usage examples in docstrings

- [x] 11. Final checkpoint - Integration testing
  - Ensure all tests pass, ask the user if questions arise.
  - Verify Docker Compose brings up all services successfully
  - Test end-to-end flow: data generation → storage → API → frontend display
  - Verify Parquet files are created (10-15 files per table)
  - Confirm split view displays both Geometry and Geography maps correctly
