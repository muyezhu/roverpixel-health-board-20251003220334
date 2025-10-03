#!/bin/bash

# Example script showing how to use the checkpoint and restore API endpoints

echo "=== Health Dashboard Checkpoint/Restore Example ==="
echo ""

# Base URL for the API
BASE_URL="http://localhost:5000/api"

echo "1. Creating a checkpoint of current health data..."
curl -X POST "${BASE_URL}/checkpoint" \
  -H "Content-Type: application/json" \
  | python3 -m json.tool

echo ""
echo "2. The health data has been saved to 'health_data.json'"
echo "   You can view it with: cat health_data.json"

echo ""
echo "3. To restore from a checkpoint:"
curl -X POST "${BASE_URL}/restore" \
  -H "Content-Type: application/json" \
  | python3 -m json.tool

echo ""
echo "=== Done ==="