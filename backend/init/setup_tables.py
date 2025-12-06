"""
Iceberg table initialization script.
Creates Geometry and Geography tables if they don't exist.
"""
import logging
from typing import Tuple
from pyiceberg.exceptions import NoSuchTableError, NamespaceAlreadyExistsError
from backend.config.iceberg_config import get_catalog
from backend.models.schemas import get_geometry_schema, get_geography_schema

logger = logging.getLogger(__name__)

# Table names
GEOMETRY_TABLE_NAME = "geometry_polygons"
GEOGRAPHY_TABLE_NAME = "geography_polygons"
NAMESPACE = "geo_demo"


def create_namespace_if_not_exists(catalog) -> bool:
    """
    Create namespace (database) if it doesn't exist.
    
    Args:
        catalog: Iceberg catalog instance
        
    Returns:
        bool: True if namespace was created or already exists
    """
    logger.debug(f"Checking if namespace exists: {NAMESPACE}")
    
    try:
        catalog.create_namespace(NAMESPACE)
        logger.info(f"Successfully created namespace: {NAMESPACE}")
        return True
    except NamespaceAlreadyExistsError:
        logger.info(f"Namespace already exists: {NAMESPACE}")
        return True
    except Exception as e:
        logger.error(f"Failed to create namespace {NAMESPACE}: {str(e)}", exc_info=True)
        raise


def create_geometry_table(catalog) -> bool:
    """
    Create Geometry table if it doesn't exist.
    
    Args:
        catalog: Iceberg catalog instance
        
    Returns:
        bool: True if table was created or already exists
        
    Raises:
        Exception: If table creation fails
    """
    table_identifier = f"{NAMESPACE}.{GEOMETRY_TABLE_NAME}"
    
    logger.debug(f"Checking if Geometry table exists: {table_identifier}")
    
    try:
        # Check if table already exists
        catalog.load_table(table_identifier)
        logger.info(f"Geometry table already exists: {table_identifier}")
        return True
    except NoSuchTableError:
        # Table doesn't exist, create it
        logger.info(f"Geometry table not found. Creating new table: {table_identifier}")
        try:
            schema = get_geometry_schema()
            logger.debug(f"Using schema with {len(schema.fields)} fields")
            
            catalog.create_table(
                identifier=table_identifier,
                schema=schema,
            )
            logger.info(f"Successfully created Geometry table: {table_identifier}")
            return True
        except Exception as e:
            logger.error(f"Failed to create Geometry table: {str(e)}", exc_info=True)
            raise


def create_geography_table(catalog) -> bool:
    """
    Create Geography table if it doesn't exist.
    
    Args:
        catalog: Iceberg catalog instance
        
    Returns:
        bool: True if table was created or already exists
        
    Raises:
        Exception: If table creation fails
    """
    table_identifier = f"{NAMESPACE}.{GEOGRAPHY_TABLE_NAME}"
    
    logger.debug(f"Checking if Geography table exists: {table_identifier}")
    
    try:
        # Check if table already exists
        catalog.load_table(table_identifier)
        logger.info(f"Geography table already exists: {table_identifier}")
        return True
    except NoSuchTableError:
        # Table doesn't exist, create it
        logger.info(f"Geography table not found. Creating new table: {table_identifier}")
        try:
            schema = get_geography_schema()
            logger.debug(f"Using schema with {len(schema.fields)} fields")
            
            catalog.create_table(
                identifier=table_identifier,
                schema=schema,
            )
            logger.info(f"Successfully created Geography table: {table_identifier}")
            return True
        except Exception as e:
            logger.error(f"Failed to create Geography table: {str(e)}", exc_info=True)
            raise


def initialize_tables() -> Tuple[bool, bool]:
    """
    Initialize both Geometry and Geography tables.
    
    Returns:
        Tuple[bool, bool]: (geometry_success, geography_success)
        
    Raises:
        ConnectionError: If catalog connection fails
        Exception: If table creation fails
    """
    logger.info("Starting table initialization process")
    
    try:
        # Get catalog connection
        logger.debug("Obtaining catalog connection")
        catalog = get_catalog()
        logger.info("Catalog connection established")
        
        # Create namespace
        logger.info(f"Creating namespace: {NAMESPACE}")
        create_namespace_if_not_exists(catalog)
        
        # Create tables
        logger.info("Creating Iceberg tables")
        geometry_success = create_geometry_table(catalog)
        geography_success = create_geography_table(catalog)
        
        if geometry_success and geography_success:
            logger.info("Successfully initialized all tables")
        else:
            logger.warning("Some tables failed to initialize")
            
        return geometry_success, geography_success
        
    except ConnectionError as e:
        logger.error(f"Failed to connect to catalog: {str(e)}", exc_info=True)
        raise
    except Exception as e:
        logger.error(f"Table initialization failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    # Configure logging
    from backend.config.logging_config import setup_logging
    setup_logging()
    
    try:
        logger.info("Starting table initialization")
        initialize_tables()
        logger.info("Table initialization completed successfully")
        print("Table initialization completed successfully")
    except Exception as e:
        logger.error(f"Table initialization failed: {str(e)}", exc_info=True)
        print(f"Table initialization failed: {str(e)}")
        exit(1)
