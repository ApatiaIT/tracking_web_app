from flask import Flask, render_template, request, redirect, jsonify, abort
from api_utils import get_container_data
from db_utils import upsert_container, get_container_by_id, get_all_containers, set_random_timer_for_all
from json_utils import save_container_json
from datetime import datetime, date
from zoneinfo import ZoneInfo
import os
import json

app = Flask(__name__)
API_TOKEN = "78dfa361fea500c066c7ee5b45d59ab782a5"

def check_token():
    token = request.headers.get("Authorization")
    if token != API_TOKEN:
        abort(401, description="Unauthorized")

JSON_PATH = "json/containers"

def format_datetime(dt):
    if isinstance(dt, datetime):
        return dt.astimezone(ZoneInfo("America/New_York")).strftime('%m/%d/%y %H.%M.%S')
    elif isinstance(dt, date):
        return dt.strftime('%m/%d/%y')
    return str(dt)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        container_number = request.form['container']
        company = request.form['company']
        return update_container(container_number, company)

    rows = get_all_containers()
    containers = []
    now = datetime.now(ZoneInfo("America/New_York"))
    
    total_containers = len(rows)
    arrived_containers = 0
    active_containers = 0
    
    for row in rows:
        container = {
            "id": row[0],
            "created": row[1],
            "container": row[2],
            "from_city": row[3],
            "to_city": row[4],
            "route": row[5],
            "arrival_date": row[6],
            "company": row[7],
            "last_updated": row[8],
            "json_data": row[9],
            "timer_time": row[10],
        }
        
        if container["arrival_date"]:
            remaining_days = (container["arrival_date"] - now.date()).days
            if remaining_days < 0:
                arrived_containers += 1
            else:
                active_containers += 1
        else:
            active_containers += 1
            
        containers.append(container)

    return render_template(
        'index.html',
        containers=containers,
        format_datetime=format_datetime,
        now=now,
        page=1,
        total_pages=1,
        total_containers=total_containers,
        arrived_containers=arrived_containers,
        active_containers=active_containers
    )

def update_container(container_number, company):
    created = datetime.now(ZoneInfo("America/New_York"))
    last_updated = created
    from_city, to_city, arrival_date, data = get_container_data(container_number, company)
    upsert_container(created, container_number, from_city, to_city, arrival_date, company, last_updated, json_data=data)
    os.makedirs(JSON_PATH, exist_ok=True)
    with open(f"{JSON_PATH}/{container_number}.json", "w") as f:
        json.dump(data, f, indent=2)
    return redirect('/')

@app.route('/delete/<int:container_id>', methods=['POST'])
def delete_container(container_id):
    from db_utils import get_connection
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM containers WHERE id = %s", (container_id,))
        conn.commit()
        cur.close()
        conn.close()
        return jsonify(success=True)
    except Exception as e:
        print(f"Delete error: {e}")
        return jsonify(success=False, error=str(e)), 500

@app.route('/view_json/<int:container_id>')
def view_json(container_id):
    _, _, json_data = get_container_by_id(container_id)
    return jsonify(json_data)

@app.route('/refresh/<int:container_id>', methods=['POST'])
def refresh_container(container_id):
    container_number, company, _ = get_container_by_id(container_id)
    from_city, to_city, arrival_date, data = get_container_data(container_number, company)
    now = datetime.now(ZoneInfo("America/New_York"))
    upsert_container(now, container_number, from_city, to_city, arrival_date, company, now, json_data=data)
    os.makedirs(JSON_PATH, exist_ok=True)
    with open(f"{JSON_PATH}/{container_number}.json", "w") as f:
        json.dump(data, f, indent=2)
    return jsonify(success=True)

@app.route('/api/container_data')
def api_container_data():
    check_token()
    container = request.args.get("container")
    company = request.args.get("company")
    if not container or not company:
        return jsonify({"error": "Missing container or company"}), 400

    from db_utils import get_connection
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT json FROM containers WHERE container = %s AND company = %s", (container, company))
    row = cur.fetchone()
    if row and row[0]:
        try:
            data = json.loads(row[0])
            cur.close()
            conn.close()
            return jsonify(data)
        except Exception as e:
            print(f"Invalid JSON in DB for {container}: {e}")

    json_file_path = f"{JSON_PATH}/{container}.json"
    if os.path.exists(json_file_path):
        try:
            with open(json_file_path, 'r') as f:
                data = json.load(f)
                cur.close()
                conn.close()
                return jsonify(data)
        except Exception as e:
            print(f"Failed to read JSON file {json_file_path}: {e}")

    created = datetime.now(ZoneInfo("America/New_York"))
    last_updated = created
    from_city, to_city, arrival_date, data = get_container_data(container, company)
    upsert_container(created, container, from_city, to_city, arrival_date, company, last_updated, json_data=data)
    os.makedirs(JSON_PATH, exist_ok=True)
    with open(f"{JSON_PATH}/{container}.json", "w") as f:
        json.dump(data, f, indent=2)

    cur.close()
    conn.close()
    return jsonify(data)

@app.route('/set_timer_window', methods=['POST'])
def set_timer_window():
    try:
        data = request.get_json()
        start = data.get("start")
        end = data.get("end")
        if not start or not end:
            return jsonify(success=False, error="Missing time range"), 400

        set_random_timer_for_all(start, end)
        return jsonify(success=True)
    except Exception as e:
        print(f"Failed to save timer: {e}")
        return jsonify(success=False, error=str(e)), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
