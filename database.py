import sqlite3
database_name = "contact.db"
def setup_database():
    conn = sqlite3.connect(database_name)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT DEFAULT 'user' )""")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS contacts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT,
            photo_path TEXT,
            user_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(id))""")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    setup_database()
    print("Database setup completed!")
