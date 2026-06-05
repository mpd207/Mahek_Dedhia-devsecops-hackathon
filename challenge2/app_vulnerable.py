import os
import pickle
import sqlite3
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

# Flaw A — Command Injection
@app.route('/ping')
def ping():
    host = request.args.get('host')
    result = os.system(f"ping -c 1 {host}")  # ← dangerous
    return str(result)

# Flaw B — SQL Injection
@app.route('/user')
def get_user():
    username = request.args.get('name')
    query = f"SELECT * FROM users WHERE name = '{username}'"  # ← dangerous
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    return str(results)

# Flaw C — Insecure Deserialization
@app.route('/load', methods=['POST'])
def load_data():
    data = pickle.loads(request.data)  # ← dangerous
    return str(data)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
