"""
Sample data loading script for Las Vegas polygons.
Generates and loads sample polygon data into both Geometry and Geography tables.
"""
import logging
from backend.services.data_generator import generate_las_vegas_polygons
from backend.repositories.iceberg_repository import IcebergRepository

logger = logging.getLogger(__name__)


def load_sample_data(
    num_polygons: int = 255,
    batch_size: int = 50
) -> bool:
    """
    Generate and load sample polygon data into Iceberg tables.
    
    This function generates random polygons within the Las Vegas area
    and inserts them into both Geometry and Geography tables in batches.
    
    Args:
        num_polygons: Number of polygons to generate (default: 1000)
        batch_size: Number of records per batch (default: 100)
        
    Returns:
        bool: True if data loading was successful
        
    Raises:
        Exception: If data generation or insertion fails
    """
    try:
        logger.info(f"Starting sample data generation: {num_polygons} polygons")
        
        # Generate sample polygons
        polygons = generate_las_vegas_polygons(count=num_polygons)
        logger.info(f"Generated {len(polygons)} polygons")
        
        # Initialize repository
        repository = IcebergRepository()
        
        # Insert polygons in batches to both tables
        logger.info(f"Inserting polygons in batches of {batch_size}")
        total_inserted = repository.insert_polygons_in_batches(
            polygons=polygons,
            batch_size=batch_size,
            table_type="both"  # Insert into both Geometry and Geography tables
        )
        
        logger.info(f"Successfully loaded {total_inserted} polygons into both tables")
        return True
        
    except Exception as e:
        logger.error(f"Failed to load sample data: {str(e)}")
        raise


def check_existing_data() -> bool:
    """
    Check if data already exists in the tables.
    
    Returns:
        bool: True if data exists in either table
    """
    try:
        repository = IcebergRepository()
        
        # Check geometry table
        geometry_polygons = repository.get_all_polygons(table_type="geometry")
        
        if len(geometry_polygons) > 0:
            logger.info(f"Found {len(geometry_polygons)} existing polygons in Geometry table")
            return True
        
        return False
        
    except Exception as e:
        logger.warning(f"Could not check existing data: {str(e)}")
        return False


if __name__ == "__main__":
    # Configure logging
    from backend.config.logging_config import setup_logging
    setup_logging()
    
    try:
        logger.info("Starting sample data loading process")
        
        # Check if data already exists
        if check_existing_data():
            logger.info("Data already exists in tables. Skipping data generation.")
            print("Data already exists in tables. Skipping data generation.")
        else:
            # Load sample data
            load_sample_data(num_polygons=255, batch_size=50)
            logger.info("Sample data loading completed successfully")
            print("Sample data loading completed successfully")
    except Exception as e:
        logger.error(f"Sample data loading failed: {str(e)}", exc_info=True)
        print(f"Sample data loading failed: {str(e)}")
        exit(1)
