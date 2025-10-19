
"""
Secured Web Application after remediation
"""

import sqlite3
import bcrypt
import json
import os
from flask import Flask, request, session
from markupsafe import escape

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'fallback-secret-change-in-production')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = True

def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users
                    (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT)''')
    password_hash = bcrypt.hashpw('admin123'.encode(), bcrypt.gensalt())
    cursor.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', ?)", (password_hash,))
    conn.commit()
    conn.close()

def verify_password(password, hashed):
    return bcrypt.checkpw(password.encode(), hashed)

@app.route('/')
def index():
    user_input = request.args.get('name', '')
    
    return f"<h1>Welcome {escape(user_input)}!</h1>"

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and verify_password(password, user[2]):

            session['user'] = json.dumps({'id': user[0], 'username': user[1]})
            return "Login successful!"
        else:
            return "Invalid credentials"
    
    return '''
    <form method="POST">
    <input type="text" name="username" placeholder="Username">
    <input type="password" name="password" placeholder="Password">
    <input type="submit" value="Login">
    </form>
    '''

if __name__ == '__main__':
    init_db()
    app.run(debug=False, host='127.0.0.1', port=5000)
