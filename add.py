import bcrypt, sqlite3

hashed = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt())
conn = sqlite3.connect("contact.db")
cur = conn.cursor()
cur.execute("INSERT INTO users(username, password, role) VALUES (?,?,?)", ("admin1", hashed, "admin"))
conn.commit()
conn.close()

print("Admin created successfully!")
