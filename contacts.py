import sqlite3
import os
from database import database_name

photos_dir = "photos"
os.makedirs(photos_dir, exist_ok=True)

def add_contact(user_id, name, phone, email, uploaded_file):
    photo_blob=None
    if uploaded_file:
        photo_blob = uploaded_file.read()
    
    conn = sqlite3.connect(database_name)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO contacts(name, phone, email, photo, user_id)
        VALUES (?, ?, ?, ?, ?)
    """, (name, phone, email, photo_blob, user_id))
    conn.commit()
    conn.close()


def view_contacts(user_id):
    conn = sqlite3.connect(database_name)
    cur = conn.cursor()
    cur.execute("SELECT id, name, phone, email, photo FROM contacts WHERE user_id=?", (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

def update_contact(contact_id, user_id, name, phone, email):
    conn = sqlite3.connect(database_name)
    cur = conn.cursor()
    cur.execute("""
        UPDATE contacts
        SET name=?, phone=?, email=?
        WHERE id=? AND user_id=?
    """, (name, phone, email, contact_id, user_id))
    conn.commit()
    conn.close()
    return True

def delete_contact(contact_id, user_id):
    conn = sqlite3.connect(database_name)
    cur = conn.cursor()
    cur.execute("DELETE FROM contacts WHERE id=? AND user_id=?", (contact_id, user_id))
    conn.commit()
    conn.close()

def update_contact_photo(contact_id, uploaded_file):
    if uploaded_file:
        photo_blob = uploaded_file.read()

        conn = sqlite3.connect(database_name)
        cur = conn.cursor()
        cur.execute("UPDATE contacts SET photo=? WHERE id=?", (photo_blob, contact_id))
        conn.commit()
        conn.close()
        
        return True
    return False
