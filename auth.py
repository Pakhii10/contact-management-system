import sqlite3
import bcrypt
from database import database_name
def register_user(username, password, email,role="user"):
    conn = sqlite3.connect(database_name)
    cur = conn.cursor()
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    cur.execute("SELECT * FROM users WHERE username=? ", (username,))
    if cur.fetchone():
        conn.close()
        return False, "Username already exists. Please choose another username."
    
    cur.execute("SELECT * FROM users WHERE email=? ", (email,))
    if cur.fetchone():
        conn.close()
        return False, "An account already exists with this email."
    
    
    cur.execute("INSERT INTO users(username, password,email,role) VALUES (?,?,?,?)", (username, hashed,email,role))
    conn.commit()
    conn.close()
    return True, "Registration successful"

def login_user(username, password):
    conn = sqlite3.connect(database_name)
    cur = conn.cursor()
    cur.execute("SELECT id, password, role FROM users WHERE username=?", (username,))
    user = cur.fetchone()
    conn.close()
    
    if user:
        stored_hash = user[1]
        if bcrypt.checkpw(password.encode(), stored_hash):
            return True, user[0], user[2]
    return False, None, None
