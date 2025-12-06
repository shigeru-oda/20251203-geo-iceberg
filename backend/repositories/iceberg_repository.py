"""
Iceberg repository for polygon data operations.
Handles reading and writing polygon data to Iceberg tables.
"""
import logging
from typing import List
from datetime import datetime
import struct
import pyarrow as pa
from backend.config.iceberg_config import get_catalog
from backend.models.polygon import Polygon
from backend.init.setup_tables import NAMESPACE, GEOMETRY_TABLE_NAME, GEOGRAPHY_TABLE_NAME

logger = logging.getLogger(__name__)


def coordinates_to_wkb(coordinates: List[tuple]) -> bytes:
    """
    Convert polygon coordinates to WKB (Well-Known Binary) format.
    
    This is a simplified WKB encoding for polygons. In production, you would
    use a library like Shapely, but for this demo we'll create a basic implementation.
    
    WKB Format for Polygon:
    - Byte order (1 byte): 1 for little-endian
    - WKB type (4 bytes): 3 for Polygon
    - Number of rings (4 bytes): 1 for simple polygon
    - Number of points (4 bytes)
    - Points (16 bytes each): x (lon) and y (lat) as doubles
    
    Args:
        coordinates: List of (lon, lat) tuples
        
    Returns:
        bytes: WKB representation of the polygon
        
    Example:
        >>> coords = [(-115.1, 36.1), (-115.0, 36.1), (-115.0, 36.2), (-115.1, 36.2), (-115.1, 36.1)]
        >>> wkb = coordinates_to_wkb(coords)
        >>> len(wkb)  # 1 + 4 + 4 + 4 + (5 * 16) = 93 bytes
        93
    """
    # Start with byte order marker (1 byte)
    # '<B' = unsigned char, little-endian
    # Value 1 indicates little-endian byte order
    wkb = struct.pack('<B', 1)
    
    # WKB geometry type (4 bytes)
    # '<I' = unsigned int, little-endian
    # Value 3 represents Polygon type in WKB specification
    wkb += struct.pack('<I', 3)
    
    # Number of rings (4 bytes)
    # Simple polygons have 1 exterior ring (no holes)
    # Complex polygons can have additional interior rings for holes
    wkb += struct.pack('<I', 1)
    
    # Number of points in the ring (4 bytes)
    wkb += struct.pack('<I', len(coordinates))
    
    # Encode each coordinate point as two doubles (16 bytes total per point)
    # '<d' = double (8 bytes), little-endian
    for lon, lat in coordinates:
        wkb += struct.pack('<d', lon)  # x coordinate (longitude)
        wkb += struct.pack('<d', lat)  # y coordinate (latitude)
    
    return wkb


def wkb_to_coordinates(wkb: bytes) -> List[tuple]:
    """
    Convert WKB (Well-Known Binary) format back to coordinates.
    
    Reverses the encoding performed by coordinates_to_wkb().
    Reads the binary data sequentially to extract polygon coordinates.
    
    Args:
        wkb: WKB representation of the polygon
        
    Returns:
        List of (lon, lat) tuples
        
    Example:
        >>> wkb = b'\\x01\\x03\\x00\\x00\\x00\\x01\\x00\\x00\\x00...'
        >>> coords = wkb_to_coordinates(wkb)
        >>> len(coords)
        5
    """
    offset = 0
    
    # Read byte order (1 byte)
    # This tells us how to interpret multi-byte values
    byte_order = struct.unpack_from('<B', wkb, offset)[0]
    offset += 1
    
    # Read WKB geometry type (4 bytes)
    # Should be 3 for Polygon
    wkb_type = struct.unpack_from('<I', wkb, offset)[0]
    offset += 4
    
    # Read number of rings (4 bytes)
    # For simple polygons, this is 1
    num_rings = struct.unpack_from('<I', wkb, offset)[0]
    offset += 4
    
    # Read number of points in the ring (4 bytes)
    num_points = struct.unpack_from('<I', wkb, offset)[0]
    offset += 4
    
    # Read each coordinate point (16 bytes per point)
    coordinates = []
    for _ in range(num_points):
        # Read longitude (8 bytes)
        lon = struct.unpack_from('<d', wkb, offset)[0]
        offset += 8
        
        # Read latitude (8 bytes)
        lat = struct.unpack_from('<d', wkb, offset)[0]
        offset += 8
        
        coordinates.append((lon, lat))
    
    return coordinates


class IcebergRepository:
    """Repository for managing polygon data in Iceberg tables."""
    
    def __init__(self):
        """Initialize repository with catalog connection."""
        self.catalog = get_catalog()
        self.geometry_table_id = f"{NAMESPACE}.{GEOMETRY_TABLE_NAME}"
        self.geography_table_id = f"{NAMESPACE}.{GEOGRAPHY_TABLE_NAME}"
    
    def insert_polygons_batch(
        self,
        polygons: List[Polygon],
        table_type: str = "both"
    ) -> bool:
        """
        Insert a batch of polygons into Iceberg table(s).
        
        Args:
            polygons: List of Polygon objects to insert
            table_type: Which table(s) to insert into - "geometry", "geography", or "both"
            
        Returns:
            bool: True if insertion was successful
            
        Raises:
            ValueError: If table_type is invalid
            Exception: If insertion fails
        """
        if table_type not in ["geometry", "geography", "both"]:
            raise ValueError(f"Invalid table_type: {table_type}")
        
        logger.debug(f"Preparing to insert {len(polygons)} polygons into {table_type} table(s)")
        
        try:
            # Prepare records for insertion
            records = []
            for polygon in polygons:
                # Convert coordinates to WKB format
                wkb = coordinates_to_wkb(polygon.coordinates)
                
                record = {
                    "id": polygon.id,
                    "name": polygon.name,
                    "polygon_wkb": wkb,
                    "created_at": polygon.created_at,
                }
                records.append(record)
            
            logger.debug(f"Converted {len(records)} polygons to WKB format")
            
            # Insert into geometry table
            if table_type in ["geometry", "both"]:
                logger.debug(f"Loading Geometry table: {self.geometry_table_id}")
                geometry_table = self.catalog.load_table(self.geometry_table_id)
                
                # Get the PyArrow schema from Iceberg table schema using schema_to_pyarrow
                from pyiceberg.io.pyarrow import schema_to_pyarrow
                arrow_schema = schema_to_pyarrow(geometry_table.schema())
                
                # Convert records to PyArrow Table with Iceberg-derived schema
                arrow_table = pa.Table.from_pylist(records, schema=arrow_schema)
                logger.debug(f"Converted records to PyArrow table with {len(arrow_table)} rows")
                
                geometry_table.append(arrow_table)
                logger.info(f"Successfully inserted {len(records)} records into Geometry table")
            
            # Insert into geography table
            if table_type in ["geography", "both"]:
                logger.debug(f"Loading Geography table: {self.geography_table_id}")
                geography_table = self.catalog.load_table(self.geography_table_id)
                
                # Get the PyArrow schema from Iceberg table schema using schema_to_pyarrow
                from pyiceberg.io.pyarrow import schema_to_pyarrow
                arrow_schema = schema_to_pyarrow(geography_table.schema())
                
                # Convert records to PyArrow Table with Iceberg-derived schema
                arrow_table = pa.Table.from_pylist(records, schema=arrow_schema)
                logger.debug(f"Converted records to PyArrow table with {len(arrow_table)} rows")
                
                geography_table.append(arrow_table)
                logger.info(f"Successfully inserted {len(records)} records into Geography table")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to insert polygons into {table_type} table(s): {str(e)}", exc_info=True)
            raise
    
    def insert_polygons_in_batches(
        self,
        polygons: List[Polygon],
        batch_size: int = 100,
        table_type: str = "both"
    ) -> int:
        """
        Insert polygons in batches to both Geometry and Geography tables.
        
        This method splits the polygon list into batches and inserts them
        sequentially. This helps create multiple Parquet files in Iceberg.
        
        Args:
            polygons: List of Polygon objects to insert
            batch_size: Number of records per batch (default: 100)
            table_type: Which table(s) to insert into - "geometry", "geography", or "both"
            
        Returns:
            int: Total number of polygons inserted
            
        Raises:
            Exception: If any batch insertion fails
        """
        total_inserted = 0
        
        # Split into batches
        for i in range(0, len(polygons), batch_size):
            batch = polygons[i:i + batch_size]
            
            try:
                self.insert_polygons_batch(batch, table_type=table_type)
                total_inserted += len(batch)
                logger.info(f"Batch {i // batch_size + 1}: Inserted {len(batch)} polygons "
                          f"(Total: {total_inserted}/{len(polygons)})")
            except Exception as e:
                logger.error(f"Failed to insert batch {i // batch_size + 1}: {str(e)}")
                raise
        
        logger.info(f"Successfully inserted {total_inserted} polygons in "
                   f"{(len(polygons) + batch_size - 1) // batch_size} batches")
        return total_inserted
    
    def get_all_polygons(self, table_type: str = "geometry") -> List[Polygon]:
        """
        Retrieve all polygons from specified table.
        
        Args:
            table_type: Which table to query - "geometry" or "geography"
            
        Returns:
            List of Polygon objects
            
        Raises:
            ValueError: If table_type is invalid
            Exception: If query fails
        """
        if table_type not in ["geometry", "geography"]:
            raise ValueError(f"Invalid table_type: {table_type}")
        
        logger.debug(f"Starting query for all polygons from {table_type} table")
        
        try:
            # Load the appropriate table
            table_id = (self.geometry_table_id if table_type == "geometry" 
                       else self.geography_table_id)
            logger.debug(f"Loading table: {table_id}")
            table = self.catalog.load_table(table_id)
            
            # Scan table and convert to Polygon objects
            logger.debug(f"Scanning {table_type} table")
            polygons = []
            scan = table.scan()
            
            invalid_count = 0
            for record in scan.to_arrow().to_pylist():
                # Convert WKB back to coordinates
                coordinates = wkb_to_coordinates(record["polygon_wkb"])
                
                # Validate coordinates
                if not self._validate_coordinates(coordinates):
                    logger.warning(f"Invalid coordinates for polygon {record['id']} in {table_type} table")
                    invalid_count += 1
                    continue
                
                polygon = Polygon(
                    id=record["id"],
                    name=record["name"],
                    coordinates=coordinates,
                    data_type=table_type,
                    created_at=record["created_at"]
                )
                polygons.append(polygon)
            
            if invalid_count > 0:
                logger.warning(f"Skipped {invalid_count} polygons with invalid coordinates")
            
            logger.info(f"Successfully retrieved {len(polygons)} valid polygons from {table_type} table")
            return polygons
            
        except Exception as e:
            logger.error(f"Failed to retrieve polygons from {table_type} table: {str(e)}", exc_info=True)
            raise
    
    def _validate_coordinates(self, coordinates: List[tuple]) -> bool:
        """
        Validate that coordinates are in valid longitude-latitude format.
        
        Args:
            coordinates: List of (lon, lat) tuples
            
        Returns:
            bool: True if all coordinates are valid
        """
        for lon, lat in coordinates:
            # Longitude must be between -180 and 180
            if lon < -180 or lon > 180:
                return False
            # Latitude must be between -90 and 90
            if lat < -90 or lat > 90:
                return False
        return True
