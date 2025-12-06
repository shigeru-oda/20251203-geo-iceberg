"""
Iceberg catalog configuration with MinIO backend support.
Provides connection utilities with retry logic.
"""
import os
import time
import logging
from typing import Optional
from pyiceberg.catalog import load_catalog
from pyiceberg.catalog.rest import RestCatalog
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class IcebergConfig:
    """Configuration manager for PyIceberg catalog with MinIO backend."""
    
    def __init__(self):
        self.aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID", "minioadmin")
        self.aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin")
        self.aws_region = os.getenv("AWS_REGION", "us-east-1")
        self.s3_endpoint = os.getenv("S3_ENDPOINT", "http://minio:9000")
        # Remove leading slash from warehouse path for S3 bucket name
        warehouse_path_raw = os.getenv("ICEBERG_WAREHOUSE_PATH", "/warehouse")
        self.warehouse_path = warehouse_path_raw.lstrip("/")
        self.catalog_name = "default"
        
    def get_catalog_properties(self) -> dict:
        """
        Get catalog configuration properties for PyIceberg.
        
        Returns:
            dict: Catalog configuration properties
        """
        return {
            "type": "rest",
            "uri": self.s3_endpoint,
            "s3.endpoint": self.s3_endpoint,
            "s3.access-key-id": self.aws_access_key_id,
            "s3.secret-access-key": self.aws_secret_access_key,
            "s3.region": self.aws_region,
            "warehouse": f"s3://{self.warehouse_path}",
        }


def create_catalog_with_retry(
    max_retries: int = 3,
    retry_delay: float = 2.0,
    backoff_factor: float = 2.0
) -> Optional[object]:
    """
    Create Iceberg catalog connection with exponential backoff retry logic.
    
    Args:
        max_retries: Maximum number of retry attempts
        retry_delay: Initial delay between retries in seconds
        backoff_factor: Multiplier for exponential backoff
        
    Returns:
        Catalog object if successful, None otherwise
        
    Raises:
        ConnectionError: If all retry attempts fail
    """
    config = IcebergConfig()
    
    logger.info(f"Initializing Iceberg catalog connection to {config.s3_endpoint}")
    logger.debug(f"Warehouse path: {config.warehouse_path}")
    logger.debug(f"Catalog name: {config.catalog_name}")
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Attempting to connect to Iceberg catalog (attempt {attempt + 1}/{max_retries})")
            
            # For PyIceberg with S3/MinIO, we use a simple catalog configuration
            # Use /tmp for SQLite catalog DB (local filesystem)
            # Use S3 for actual data warehouse
            catalog_config = {
                "type": "sql",
                "uri": "sqlite:////tmp/iceberg_catalog.db",
                "warehouse": f"s3://{config.warehouse_path}",
                "s3.endpoint": config.s3_endpoint,
                "s3.access-key-id": config.aws_access_key_id,
                "s3.secret-access-key": config.aws_secret_access_key,
                "s3.region": config.aws_region,
            }
            
            logger.debug(f"Catalog configuration: {catalog_config}")
            
            catalog = load_catalog(config.catalog_name, **catalog_config)
            
            logger.info("Successfully connected to Iceberg catalog")
            logger.info(f"Catalog type: {type(catalog).__name__}")
            return catalog
            
        except Exception as e:
            logger.warning(f"Connection attempt {attempt + 1} failed: {str(e)}")
            
            if attempt < max_retries - 1:
                delay = retry_delay * (backoff_factor ** attempt)
                logger.info(f"Retrying in {delay} seconds...")
                time.sleep(delay)
            else:
                error_msg = f"Failed to connect to Iceberg catalog after {max_retries} attempts"
                logger.error(error_msg, exc_info=True)
                raise ConnectionError(error_msg) from e
    
    return None


def get_catalog() -> object:
    """
    Get or create Iceberg catalog instance.
    
    Returns:
        Catalog object
        
    Raises:
        ConnectionError: If catalog connection fails
    """
    return create_catalog_with_retry()
