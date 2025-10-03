from flask import Flask, jsonify, request, render_template
import datetime
import json
import os

app = Flask(__name__)

# In-memory data store
# health_data = {
#     "CategoryName": {
#         "ItemName": {"status": "unknown", "last_updated": None, "message": "", "url": ""}
#     }
# }
health_data = {}

def get_default_item_status():
    """Returns the default status dictionary for a new item."""
    return {"status": "unknown", "last_updated": None, "message": "", "url": ""}

@app.route('/')
def index():
    """Serves the main HTML page."""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def get_health_data_api():
    """API endpoint to get all health data."""
    return jsonify(health_data)

@app.route('/api/categories', methods=['POST'])
def create_category_api():
    """API endpoint to create a new category."""
    data = request.get_json()
    if not data or 'category_name' not in data:
        return jsonify({"error": "Missing category_name in request body"}), 400

    category_name = data['category_name']
    if category_name in health_data:
        return jsonify({"error": f"Category '{category_name}' already exists"}), 400

    health_data[category_name] = {}
    return jsonify({category_name: health_data[category_name]}), 201

@app.route('/api/categories/<category_name>', methods=['DELETE'])
def delete_category_api(category_name):
    """API endpoint to delete a category."""
    if category_name not in health_data:
        return jsonify({"error": f"Category '{category_name}' not found"}), 404

    del health_data[category_name]
    return jsonify({"message": f"Category '{category_name}' deleted successfully"}), 200

@app.route('/api/categories/<category_name>/items', methods=['POST'])
def create_item_api(category_name):
    """API endpoint to add a new item to a category."""
    if category_name not in health_data:
        return jsonify({"error": f"Category '{category_name}' not found"}), 404

    data = request.get_json()
    if not data or 'item_name' not in data:
        return jsonify({"error": "Missing item_name in request body"}), 400

    item_name = data['item_name']
    if item_name in health_data[category_name]:
        return jsonify({"error": f"Item '{item_name}' already exists in category '{category_name}'"}), 400

    health_data[category_name][item_name] = get_default_item_status()
    health_data[category_name][item_name]['last_updated'] = datetime.datetime.utcnow().isoformat() + 'Z'
    return jsonify({item_name: health_data[category_name][item_name]}), 201

@app.route('/api/categories/<category_name>/items/<item_name>', methods=['DELETE'])
def delete_item_api(category_name, item_name):
    """API endpoint to delete an item from a category."""
    if category_name not in health_data:
        return jsonify({"error": f"Category '{category_name}' not found"}), 404
    if item_name not in health_data[category_name]:
        return jsonify({"error": f"Item '{item_name}' not found in category '{category_name}'"}), 404

    del health_data[category_name][item_name]
    # Optional: if category becomes empty, delete it? For now, allow empty categories.
    # if not health_data[category_name]:
    #     del health_data[category_name]
    return jsonify({"message": f"Item '{item_name}' from category '{category_name}' deleted successfully"}), 200

@app.route('/api/categories/<category_name>/items/<item_name>', methods=['PUT'])
def update_item_api(category_name, item_name):
    """API endpoint to update an item's status, message, or url."""
    if category_name not in health_data:
        return jsonify({"error": f"Category '{category_name}' not found"}), 404
    if item_name not in health_data[category_name]:
        return jsonify({"error": f"Item '{item_name}' not found in category '{category_name}'"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON payload"}), 400

    item = health_data[category_name][item_name]

    valid_statuses = ["running", "down", "passing", "failing", "unknown", "up"]
    if 'status' in data:
        new_status = data['status'].lower()
        if new_status not in valid_statuses:
            return jsonify({"error": f"Invalid status. Must be one of: {', '.join(valid_statuses)}"}), 400
        item['status'] = new_status

    if 'message' in data:
        item['message'] = data['message']

    if 'url' in data:
        item['url'] = data['url']

    item['last_updated'] = datetime.datetime.utcnow().isoformat() + 'Z'

    return jsonify({item_name: item})

@app.route('/api/checkpoint', methods=['POST'])
def checkpoint_api():
    """API endpoint to save current health data to health_data.json file."""
    try:
        with open('health_data.json', 'w') as f:
            json.dump(health_data, f, indent=2)
        return jsonify({"message": "Health data checkpointed successfully", "file": "health_data.json"}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to checkpoint data: {str(e)}"}), 500

@app.route('/api/restore', methods=['POST'])
def restore_api():
    """API endpoint to restore health data from health_data.json file."""
    global health_data
    
    if not os.path.exists('health_data.json'):
        return jsonify({"error": "Checkpoint file 'health_data.json' not found"}), 404
    
    try:
        with open('health_data.json', 'r') as f:
            loaded_data = json.load(f)
        
        # Validate the loaded data structure
        if not isinstance(loaded_data, dict):
            return jsonify({"error": "Invalid data format in checkpoint file"}), 400
        
        # Replace the current health_data with loaded data
        health_data = loaded_data
        
        # Count items for reporting
        category_count = len(health_data)
        item_count = sum(len(items) for items in health_data.values())
        
        return jsonify({
            "message": "Health data restored successfully",
            "categories": category_count,
            "total_items": item_count
        }), 200
    except json.JSONDecodeError as e:
        return jsonify({"error": f"Invalid JSON in checkpoint file: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to restore data: {str(e)}"}), 500

if __name__ == '__main__':
    # Ensure Flask runs on 0.0.0.0 to be accessible externally if needed (e.g. in a container)
    # Port 5000 is standard for Flask dev.
    app.run(debug=True, host='0.0.0.0', port=5000)
