import sqlite3
import hashlib
import pickle
import subprocess
import os
from flask import Flask, request, render_template_string, session

app = Flask(__name__)
app.secret_key = 'hardcoded_secret_key'

LOGIN_TEMPLATE = '''
<html>
<body>
<form method="POST">
<input type="text" name="username" placeholder="Username">
<input type="password" name="password" placeholder="Password">
<input type="submit" value="Login">
</form>
<div>%s</div>
</body>
</html>
'''

def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users
                    (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    
    cursor.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin123')")
    conn.commit()
    conn.close()

def md5_hash(password):
    """Using weak hashing algorithm"""
    return hashlib.md5(password.encode()).hexdigest()

@app.route('/')
def index():
    user_input = request.args.get('name', '')
    
    return f"<h1>Welcome {user_input}!</h1>"

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute(query)
        user = cursor.fetchone()
        conn.close()
        
        if user:
            
            session['user'] = pickle.dumps(user)
            return "Login successful!"
        else:
            return LOGIN_TEMPLATE % "Invalid credentials"
    
    return LOGIN_TEMPLATE % ""

@app.route('/command')
def execute_command():
    
    cmd = request.args.get('cmd', 'whoami')
    result = subprocess.check_output(cmd, shell=True)
    return result

@app.route('/readfile')
def read_file():
   
    filename = request.args.get('file', '/etc/passwd')
    with open(filename, 'r') as f:
        return f"<pre>{f.read()}</pre>"

@app.route('/calc')
def calculator():
    
    expression = request.args.get('expr', '1+1')
    result = eval(expression)  
    return f"Result: {result}"

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
