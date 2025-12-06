#!/usr/bin/env python3
"""
Main initialization script for Docker container.
Runs table setup and generates sample data on first run.
Checks if data already exists to avoid duplication.
"""
import logging
import sys
import time
import os
from backend.config.logging_config import setup_logging, get_logger
from backend.init.setup_tables import initialize_tables
from backend.init.load_sample_data import check_existing_data, load_sample_data

# Configure logging
setup_logging()
logger = get_logger(__name__)


def create_minio_bucket() -> bool:
    """
    Create the MinIO bucket for Iceberg warehouse if it doesn't exist.
    
    Returns:
        bool: True if bucket exists or was created successfully
    """
    try:
        import boto3
        from botocore.exceptions import ClientError
        
        # Get configuration from environment
        endpoint_url = os.getenv("S3_ENDPOINT", "http://minio:9000")
        access_key = os.getenv("AWS_ACCESS_KEY_ID", "minioadmin")
        secret_key = os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin")
        region = os.getenv("AWS_REGION", "us-east-1")
        warehouse_path = os.getenv("ICEBERG_WAREHOUSE_PATH", "/warehouse").lstrip("/")
        
        logger.info(f"Creating S3 bucket '{warehouse_path}' if it doesn't exist...")
        
        # Create S3 client
        s3_client = boto3.client(
            's3',
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region
        )
        
        # Check if bucket exists
        try:
            s3_client.head_bucket(Bucket=warehouse_path)
            logger.info(f"✓ Bucket '{warehouse_path}' already exists")
            return True
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                # Bucket doesn't exist, create it
                logger.info(f"Bucket '{warehouse_path}' not found. Creating...")
                s3_client.create_bucket(Bucket=warehouse_path)
                logger.info(f"✓ Successfully created bucket '{warehouse_path}'")
                return True
            else:
                logger.error(f"Error checking bucket: {str(e)}")
                return False
                
    except Exception as e:
        logger.error(f"Failed to create MinIO bucket: {str(e)}", exc_info=True)
        return False


def wait_for_backend(max_retries: int = 30, retry_interval: int = 2) -> bool:
    """
    Wait for the storage backend (MinIO) to be ready.
    
    Args:
        max_retries: Maximum number of connection attempts
        retry_interval: Seconds to wait between retries
        
    Returns:
        bool: True if backend is ready, False otherwise
    """
    from backend.config.iceberg_config import get_catalog
    
    logger.info("Waiting for storage backend to be ready...")
    
    for attempt in range(1, max_retries + 1):
        try:
            catalog = get_catalog()
            logger.info(f"Successfully connected to storage backend on attempt {attempt}")
            return True
        except Exception as e:
            if attempt < max_retries:
                logger.warning(
                    f"Backend not ready (attempt {attempt}/{max_retries}): {str(e)}. "
                    f"Retrying in {retry_interval} seconds..."
                )
                time.sleep(retry_interval)
            else:
                logger.error(f"Failed to connect to backend after {max_retries} attempts")
                return False
    
    return False


def run_initialization() -> int:
    """
    Run the complete initialization process.
    
    Returns:
        int: Exit code (0 for success, 1 for failure)
    """
    try:
        logger.info("=" * 60)
        logger.info("Starting Iceberg Geo Map Application Initialization")
        logger.info("=" * 60)
        
        # Step 1: Wait for backend to be ready
        logger.info("\n[Step 1/4] Checking storage backend connectivity...")
        if not wait_for_backend():
            logger.error("Storage backend is not available. Initialization failed.")
            return 1
        
        # Step 2: Create MinIO bucket
        logger.info("\n[Step 2/4] Setting up S3 storage bucket...")
        if not create_minio_bucket():
            logger.error("Failed to create S3 bucket. Initialization failed.")
            return 1
        
        # Step 3: Initialize tables
        logger.info("\n[Step 3/4] Initializing Iceberg tables...")
        try:
            geometry_success, geography_success = initialize_tables()
            
            if not (geometry_success and geography_success):
                logger.error("Failed to initialize one or more tables")
                return 1
                
            logger.info("✓ Tables initialized successfully")
            
        except Exception as e:
            logger.error(f"Table initialization failed: {str(e)}")
            return 1
        
        # Step 4: Load sample data (if not already present)
        logger.info("\n[Step 4/4] Checking for existing data...")
        try:
            if check_existing_data():
                logger.info("✓ Data already exists in tables. Skipping data generation.")
                logger.info("  (To regenerate data, clear the warehouse volume)")
            else:
                logger.info("No existing data found. Generating sample data...")
                load_sample_data(num_polygons=255, batch_size=50)
                logger.info("✓ Sample data loaded successfully")
                
        except Exception as e:
            logger.error(f"Sample data loading failed: {str(e)}")
            return 1
        
        # Initialization complete
        logger.info("\n" + "=" * 60)
        logger.info("Initialization completed successfully!")
        logger.info("=" * 60)
        return 0
        
    except Exception as e:
        logger.error(f"Initialization failed with unexpected error: {str(e)}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit_code = run_initialization()
    sys.exit(exit_code)
