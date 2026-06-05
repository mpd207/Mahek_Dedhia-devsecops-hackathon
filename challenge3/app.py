import os
import json
import re
import sqlite3
import subprocess
from flask import Flask, request

app = Flask(__name__)

# Initialize a dummy SQLite database for SQL injection demonstration
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, role TEXT)')
    cursor.execute('INSERT OR IGNORE INTO users (id, name, role) VALUES (1, "admin", "Administrator")')
    conn.commit()
    conn.close()

init_db()

# Flaw A — Command Injection Fixed
@app.route('/ping')
def ping():
    host = request.args.get('host', '')
    # Input validation / whitelist: only allow alphanumeric, dot, and hyphen
    if not host or not re.match(r"^[a-zA-Z0-9.-]+$", host):
        return "Invalid host format", 400
    
    # Use subprocess.run safely with arguments passed as a list
    try:
        # On Windows, ping count parameter is -n instead of -c, but we support the list passing pattern
        # The prompt requires: Replace os.system() with subprocess.run() and validate/whitelist the input.
        # We pass arguments as a list.
        result = subprocess.run(["ping", "-n", "1", host], capture_output=True, text=True, timeout=5)
        return str(result.returncode)
    except Exception as e:
        return str(e), 500

# Flaw B — SQL Injection Fixed
@app.route('/user')
def get_user():
    username = request.args.get('name', '')
    # Parameterized query using sqlite3's ? placeholder syntax
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name = ?", (username,))
    results = cursor.fetchall()
    conn.close()
    return str(results)

# Flaw C — Insecure Deserialization Fixed
@app.route('/load', methods=['POST'])
def load_data():
    try:
        # Use JSON deserialization instead of pickle
        data = json.loads(request.data)
        return str(data)
    except Exception as e:
        return str(e), 400

if __name__ == '__main__':
    app.run(debug=False, port=5000)
