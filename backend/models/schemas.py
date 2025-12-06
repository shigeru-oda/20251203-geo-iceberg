"""
Iceberg table schema definitions for Geometry and Geography tables.
"""
from pyiceberg.schema import Schema
from pyiceberg.types import (
    NestedField,
    StringType,
    TimestampType,
    BinaryType,
)


def get_geometry_schema() -> Schema:
    """
    Define schema for Geometry table using PyIceberg Schema API.
    
    Geometry uses a planar (2D) coordinate system for spatial data.
    
    Returns:
        Schema: Iceberg schema for Geometry table
    """
    return Schema(
        NestedField(
            field_id=1,
            name="id",
            field_type=StringType(),
            required=True,
            doc="Unique identifier for the polygon"
        ),
        NestedField(
            field_id=2,
            name="name",
            field_type=StringType(),
            required=False,
            doc="Optional name for the polygon"
        ),
        NestedField(
            field_id=3,
            name="polygon_wkb",
            field_type=BinaryType(),
            required=True,
            doc="Polygon geometry in WKB (Well-Known Binary) format - GeometryType"
        ),
        NestedField(
            field_id=4,
            name="created_at",
            field_type=TimestampType(),
            required=True,
            doc="Timestamp when the polygon was created"
        ),
    )


def get_geography_schema() -> Schema:
    """
    Define schema for Geography table using PyIceberg Schema API.
    
    Geography uses a spherical coordinate system that accounts for Earth's curvature.
    
    Returns:
        Schema: Iceberg schema for Geography table
    """
    return Schema(
        NestedField(
            field_id=1,
            name="id",
            field_type=StringType(),
            required=True,
            doc="Unique identifier for the polygon"
        ),
        NestedField(
            field_id=2,
            name="name",
            field_type=StringType(),
            required=False,
            doc="Optional name for the polygon"
        ),
        NestedField(
            field_id=3,
            name="polygon_wkb",
            field_type=BinaryType(),
            required=True,
            doc="Polygon geometry in WKB (Well-Known Binary) format - GeographyType"
        ),
        NestedField(
            field_id=4,
            name="created_at",
            field_type=TimestampType(),
            required=True,
            doc="Timestamp when the polygon was created"
        ),
    )
