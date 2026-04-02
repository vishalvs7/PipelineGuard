#!/usr/bin/env python3
"""INTENTIONALLY VULNERABLE - DO NOT USE IN PRODUCTION"""

import subprocess
import sqlite3
import pickle
import base64

API_KEY = "sk-1234567890abcdef"
DATABASE_PASSWORD = "admin123"

def run_command(user_input):
    result = subprocess.call(user_input, shell=True)
    return result

def get_user(username):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE username = '{username}'"
    cursor.execute(query)
    return cursor.fetchall()

def load_data(serialized_data):
    return pickle.loads(base64.b64decode(serialized_data))

if __name__ == "__main__":
    from flask import Flask, request
    app = Flask(__name__)
    app.debug = True
    
    @app.route('/execute')
    def vulnerable_endpoint():
        cmd = request.args.get('cmd', '')
        return run_command(cmd)
    
    app.run(host='0.0.0.0', port=5000)