#!/bin/bash
set -e

echo "=========================================="
echo "Iceberg Geo Map Application"
echo "=========================================="

# Run initialization
echo ""
echo "Running initialization..."
python -m backend.init.initialize

# Check if initialization was successful
if [ $? -ne 0 ]; then
    echo "ERROR: Initialization failed!"
    exit 1
fi

echo ""
echo "Starting web server..."
echo "=========================================="

# Start the FastAPI web server
exec uvicorn backend.main:app --host 0.0.0.0 --port 8000
