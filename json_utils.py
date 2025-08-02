import os
import json

def save_container_json(container_number, data, container_id=None):
    save_path = f"json/containers/{container_number}"
    os.makedirs(save_path, exist_ok=True)

    filename = os.path.join(save_path, f"{container_id or 'container'}.json")
    try:
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"JSON saved to {filename}")
    except Exception as e:
        print(f"Failed to save JSON: {e}")
