import streamlit as st
import sqlite3
from auth import register_user, login_user
from contacts import add_contact, view_contacts, delete_contact,update_contact,update_contact_photo
from database import setup_database
import os


st.set_page_config(page_title="Contact Manager", layout="centered")
setup_database()

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None
if "role" not in st.session_state:
    st.session_state["role"] = None


st.markdown("""
    <style>
    section[data-testid="stSidebar"] {
        background-color: #0d2337;
        padding: 20px;
    }
    div[role="radiogroup"] > label {
        color: white !important;
        font-size: 15px;
        margin-bottom: 6px;
    }
    .logout-btn button {
        background-color: #ff5c5c !important;
        color: white !important;
        border-radius: 6px;
        height: 40px;
        width: 100%;
        margin-top: 20px;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

with st.sidebar:
    # Logged Out state
    if st.session_state["user_id"] is None:
        st.markdown("<h2 style='color:#61a5ff;'>Welcome</h2>", unsafe_allow_html=True)
        nav = st.radio("Navigation", ["Login", "Register"])
    else:
        # For Admin UI
        if st.session_state["role"] == "admin":
            st.markdown("<h2 style='color:#61a5ff;'>Hello, admin</h2>", unsafe_allow_html=True)
            nav = st.radio("Navigation", ["Users", "Logout"])
        else:
            st.markdown("<h2 style='color:#61a5ff;'>Hello, User</h2>", unsafe_allow_html=True)
            nav = st.radio("Navigation", ["Contacts", "My Profile", "Logout"])

        # Logout Button
        if nav == "Logout":
            st.session_state["user_id"] = None
            st.session_state["role"] = None
            st.success("Logged out!")
            st.rerun()

if nav == "Register":
    st.title("Register")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    email = st.text_input("Email")
    if st.button("Register"):
        status, msg = register_user(username, password,email)
        if status:
          st.success(msg)
        else:
          st.error(msg)

elif nav == "Login":
    st.title("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        status, user_id,role = login_user(username, password)
        st.session_state["role"]=role
        if status:
            st.session_state["user_id"] = user_id
            if role == "admin":
                st.success("Admin Login Successful")
            else:
                st.success("Login Successful")
            st.rerun()
        else:
            st.error("Invalid Credentials")

elif nav == "Users" and st.session_state["role"] == "admin":
    if st.session_state["user_id"] is None:
        st.warning("Please login first!")
    else:
        st.title("Registered Users")
        conn = sqlite3.connect("contact.db")
        cur = conn.cursor()
        cur.execute("SELECT id, username,email, role FROM users")
        rows = cur.fetchall()
        # conn.close()

        for u in rows:
            id,username,email,role=u
            with st.container():
                cols = st.columns([3,1,1])
                with cols[0]:
                    st.write(f"{id} | {username} | {email} | {role}")

                with cols[1]:
                    if role=="admin":
                        st.button("Update", key=f"up_{id}", disabled=True)
                    else:
                        if st.button("Update", key=f"up_{id}"):
                          st.session_state["edit_user"] = {
                              "id": id,
                              "username": username,
                              "email": email,
                              "role":role
                            }
                          st.rerun()

                        
                with cols[2]:
                    if role=="admin":
                        st.button("Delete", key=f"del_{id}", disabled=True)
                    else:
                        if st.button("Delete", key=f"del_{id}"):
                            cur.execute("DELETE FROM users WHERE id=?",(id,))
                            conn.commit()
                            conn.close()
                            st.success(f"user {username} deleted!")
                            st.rerun()
    # UPDATE USER FORM
if "edit_user" in st.session_state and st.session_state["edit_user"]:
        data = st.session_state["edit_user"]

        st.subheader(f"Edit User: {data['username']}")

        new_username = st.text_input("Username", value=data["username"])
        new_email = st.text_input("Email", value=data["email"])
        new_role = st.selectbox("Role", ["user", "admin"], index=0 if data["role"]=="user" else 1)

        if st.button("Save Changes"):
            conn = sqlite3.connect("contact.db")
            cur = conn.cursor()
            cur.execute(
                "UPDATE users SET username=?, email=?, role=? WHERE id=?",
                (new_username, new_email, new_role, data["id"])
            )
            conn.commit()
            conn.close()
            st.success("User updated!")
            st.session_state["edit_user"] = None
            st.rerun()

        if st.button("Cancel"):
            st.session_state["edit_user"] = None
            st.rerun()


elif nav == "Contacts":
    if st.session_state["user_id"] is None:
        st.warning("Please login first!")
    else:
        st.title("Your Contacts")

        # ADD CONTACT FORM
        with st.expander("Add New Contact"):
            name = st.text_input("Name")
            phone = st.text_input("Phone")
            email = st.text_input("Email")
            uploaded_photo = st.file_uploader("Upload Photo", type=["jpg", "png"])

            if st.button("Save Contact"):
                add_contact(st.session_state["user_id"], name, phone, email, uploaded_photo)
                st.success("Contact added!")
                st.rerun()

        # DISPLAY CONTACTS
        rows = view_contacts(st.session_state["user_id"])

        if not rows:
            st.info("No contacts found yet.")
        else:
            st.subheader("Saved Contacts:")

            for r in rows:
                contact_id, name, phone, email, photo_blob = r

                # Card container
                with st.container():
                    cols = st.columns([1, 3, 1])

                    # Photo column
                    with cols[0]:
                        if photo_blob:
                            st.image(photo_blob,width=120)
                        else:
                            st.write("No Photo")

                    # Details column
                    with cols[1]:
                        st.write(f"**{name}**")
                        st.write(f"{phone}")
                        st.write(f"{email}")

                    # Actions column
                    with cols[2]:
                        if st.button("Delete", key=f"del_{contact_id}"):
                            delete_contact(contact_id, st.session_state["user_id"])
                            st.success("Deleted!")
                            st.rerun()
                    #for updating contacts
                    with cols[2]:
                       if st.button("Update", key=f"up_{contact_id}"):
                          st.session_state["edit_contact"] = {
                              "id": contact_id,
                              "name": name,
                              "phone": phone,
                              "email": email,
                              "photo_blob": photo_blob
                            }
                          st.rerun()

                st.markdown("---")
# Show update form if triggered
if "edit_contact" in st.session_state and st.session_state["edit_contact"]:
    data = st.session_state["edit_contact"]
    st.subheader(f"Edit Contact: {data['name']}")

    # Text fields
    new_name = st.text_input("Name", value=data["name"], key=f"edit_name_{data['id']}")
    new_phone = st.text_input("Phone", value=data["phone"], key=f"edit_phone_{data['id']}")
    new_email = st.text_input("Email", value=data["email"], key=f"edit_email_{data['id']}")


    # Show existing photo (BLOB)
    if data["photo_blob"]:
        st.image(data["photo_blob"], width=120)
    else:
        st.write("No existing photo.")

    # Save text changes
    if st.button("Save Changes"):
        update_contact(
            data["id"],
            st.session_state["user_id"],
            new_name,
            new_phone,
            new_email
        )
        st.success("Contact updated!")
        st.session_state["edit_contact"] = None
        st.rerun()

    st.markdown("---")

    # 🔹 IMAGE UPDATE SECTION
    st.write("Update Contact Photo")
    new_photo = st.file_uploader("Choose New Photo", type=["jpg","png"], key="update_photo")

    if new_photo and st.button("Save New Photo"):
        update_contact_photo(data["id"], new_photo)
        st.success("Photo updated!")
        st.session_state["edit_contact"] = None
        st.rerun()

    st.markdown("---")

    # Cancel button
    if st.button("Cancel") or nav!="Contacts":
        st.session_state["edit_contact"] = None
        st.rerun()
    

elif nav == "My Profile":
    if st.session_state["user_id"] is None:
        st.warning("Please login first!")
    else:
        st.title("My Profile")

        conn = sqlite3.connect("contact.db")
        cur = conn.cursor()
        cur.execute("SELECT username, email, role FROM users WHERE id=?", (st.session_state["user_id"],))
        row = cur.fetchone()
        conn.close()

        username, email, role = row

        st.write(f"**Username:** {username}")
        st.write(f"**Email:** {email}")
        st.write(f"**Role:** {role}")

        st.markdown("---")
        st.subheader("Update Profile")

        new_email = st.text_input("Update Email", value=email)

        if st.button("Save Profile"):
            conn = sqlite3.connect("contact.db")
            cur = conn.cursor()
           
            
            cur.execute("UPDATE users SET email=? WHERE id=?", (new_email, st.session_state["user_id"]))
            conn.commit()
            conn.close()
            
            st.success("Profile updated!")
            st.rerun()



