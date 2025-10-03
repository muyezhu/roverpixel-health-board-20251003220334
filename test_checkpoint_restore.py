#!/usr/bin/env python3
"""Test script for checkpoint and restore API endpoints."""

import requests
import json
import time

BASE_URL = "http://localhost:5000/api"

def test_checkpoint_restore():
    """Test the checkpoint and restore functionality."""
    
    print("=== Testing Checkpoint and Restore API Endpoints ===\n")
    
    # Step 1: Create some test data
    print("1. Creating test data...")
    
    # Create categories
    categories = ["Infrastructure", "Services", "Databases"]
    for category in categories:
        response = requests.post(f"{BASE_URL}/categories", 
                                json={"category_name": category})
        print(f"   Created category: {category} - Status: {response.status_code}")
    
    # Add items to categories
    items = [
        ("Infrastructure", "Web Server", {"status": "running", "message": "Nginx is healthy", "url": "http://web.example.com"}),
        ("Infrastructure", "Load Balancer", {"status": "up", "message": "HAProxy active", "url": "http://lb.example.com"}),
        ("Services", "API Gateway", {"status": "passing", "message": "All endpoints responding", "url": "http://api.example.com"}),
        ("Services", "Auth Service", {"status": "running", "message": "OAuth2 provider active", "url": "http://auth.example.com"}),
        ("Databases", "PostgreSQL", {"status": "up", "message": "Primary DB healthy", "url": "postgresql://db.example.com"}),
        ("Databases", "Redis", {"status": "running", "message": "Cache operational", "url": "redis://cache.example.com"})
    ]
    
    for category, item_name, _ in items:
        response = requests.post(f"{BASE_URL}/categories/{category}/items", 
                                json={"item_name": item_name})
        print(f"   Added item: {item_name} to {category} - Status: {response.status_code}")
    
    # Update item statuses
    for category, item_name, status_data in items:
        response = requests.put(f"{BASE_URL}/categories/{category}/items/{item_name}",
                               json=status_data)
        print(f"   Updated status for: {item_name} - Status: {response.status_code}")
    
    print("\n2. Getting current health data...")
    response = requests.get(f"{BASE_URL}/health")
    current_data = response.json()
    print(f"   Categories: {len(current_data)}")
    print(f"   Total items: {sum(len(items) for items in current_data.values())}")
    
    # Step 2: Checkpoint the data
    print("\n3. Creating checkpoint...")
    response = requests.post(f"{BASE_URL}/checkpoint")
    print(f"   Checkpoint response: {response.json()}")
    print(f"   Status: {response.status_code}")
    
    # Step 3: Modify the data (to simulate changes)
    print("\n4. Modifying data (to test restore)...")
    # Delete a category
    response = requests.delete(f"{BASE_URL}/categories/Databases")
    print(f"   Deleted 'Databases' category - Status: {response.status_code}")
    
    # Add a new category
    response = requests.post(f"{BASE_URL}/categories", 
                            json={"category_name": "Monitoring"})
    print(f"   Added 'Monitoring' category - Status: {response.status_code}")
    
    # Check modified data
    response = requests.get(f"{BASE_URL}/health")
    modified_data = response.json()
    print(f"   Modified data - Categories: {len(modified_data)}")
    print(f"   Modified data - Total items: {sum(len(items) for items in modified_data.values())}")
    
    # Step 4: Restore from checkpoint
    print("\n5. Restoring from checkpoint...")
    response = requests.post(f"{BASE_URL}/restore")
    print(f"   Restore response: {response.json()}")
    print(f"   Status: {response.status_code}")
    
    # Step 5: Verify restoration
    print("\n6. Verifying restored data...")
    response = requests.get(f"{BASE_URL}/health")
    restored_data = response.json()
    print(f"   Restored data - Categories: {len(restored_data)}")
    print(f"   Restored data - Total items: {sum(len(items) for items in restored_data.values())}")
    
    # Compare with original
    if json.dumps(current_data, sort_keys=True) == json.dumps(restored_data, sort_keys=True):
        print("\nÔ£à SUCCESS: Data restored correctly!")
    else:
        print("\nÔØî ERROR: Restored data doesn't match original!")
    
    # Test error cases
    print("\n7. Testing error cases...")
    
    # Try to restore when file doesn't exist
    import os
    if os.path.exists('health_data.json'):
        os.remove('health_data.json')
    response = requests.post(f"{BASE_URL}/restore")
    print(f"   Restore without file - Status: {response.status_code}")
    print(f"   Error response: {response.json()}")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    try:
        test_checkpoint_restore()
    except requests.exceptions.ConnectionError:
        print("ÔØî ERROR: Could not connect to Flask server.")
        print("   Make sure the server is running with: python app.py")
    except Exception as e:
        print(f"ÔØî ERROR: {str(e)}")