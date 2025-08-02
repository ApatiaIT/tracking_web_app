import psycopg2
import json
import random
from datetime import time

DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'dbname': 'postgres',
    'user': 'postgres',
    'password': 'WQzemnr7gmwQtst'
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def upsert_container(created, container, from_city, to_city, arrival_date, company, last_updated, json_data):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM containers WHERE container = %s AND company = %s", (container, company))
    result = cur.fetchone()

    if result:
        cur.execute("""
            UPDATE containers
            SET from_city = %s, to_city = %s, arrival_date = %s, last_updated = %s, json = %s
            WHERE id = %s
        """, (from_city, to_city, arrival_date, last_updated, json.dumps(json_data), result[0]))
    else:
        random_hour = random.randint(2, 5)
        random_minute = random.randint(0, 59)
        random_time = time(hour=random_hour, minute=random_minute)
        cur.execute("""
            INSERT INTO containers (created, container, from_city, to_city, arrival_date, company, last_updated, json, timer_time)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (created, container, from_city, to_city, arrival_date, company, last_updated, json.dumps(json_data), random_time))

    conn.commit()
    cur.close()
    conn.close()

def get_container_by_id(container_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT container, company, json FROM containers WHERE id = %s", (container_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row

def get_all_containers():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, created, container, from_city, to_city, route, arrival_date, company, last_updated, json, timer_time
        FROM containers
        ORDER BY created DESC
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def set_random_timer_for_all(start_time, end_time):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM containers")
    containers = cur.fetchall()

    for row in containers:
        container_id = row[0]
        h1, m1 = map(int, start_time.split(':'))
        h2, m2 = map(int, end_time.split(':'))
        random_hour = random.randint(h1, h2)
        random_minute = random.randint(0, 59)
        random_time = time(hour=random_hour, minute=random_minute)
        print(f"Setting timer for container {container_id} at {random_time}")
        cur.execute("UPDATE containers SET timer_time = %s WHERE id = %s", (random_time, container_id))

    conn.commit()
    cur.close()
    conn.close()
