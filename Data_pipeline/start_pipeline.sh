#!/bin/bash

echo "Starting Crypto Data Pipeline..."

# ----------------------------------------
# Cleanup function (kills background jobs)
# ----------------------------------------
cleanup() {
    echo ""
    echo "Stopping all services..."
    kill $(jobs -p) 2>/dev/null
    exit 0
}

# Trigger cleanup on CTRL+C or script exit
trap cleanup SIGINT SIGTERM EXIT

# ----------------------------------------
# Start ingestion (background)
# ----------------------------------------
echo "Starting ingestion service..."
python ingestion.py &
INGEST_PID=$!
echo "Ingestion PID: $INGEST_PID"

# ----------------------------------------
# Start dashboard (background)
# ----------------------------------------
echo "Starting dashboard service..."
python dashboard.py &
DASH_PID=$!
echo "Dashboard PID: $DASH_PID"

# ----------------------------------------
# Transformation loop (foreground)
# Runs every 90 seconds
# ----------------------------------------
echo "Starting transformation scheduler (every 10 seconds)..."

while true
do
    echo "Running transform..."
    python transform.py

    echo "Sleeping 10 seconds..."
    sleep 10
done
