from database import setup_database
from auth import register_user, login_user
from contacts import add_contact, view_contacts, update_contact, delete_contact

setup_database()  

def main_menu():
    print("\n===== CONTACT SYSTEM =====")
    print("1. Register")
    print("2. Login")
    print("3. Exit")

    choice = input("Choose an option: ")
    return choice

def contact_menu(user_id):
    while True:
        print("\n===== CONTACT MENU =====")
        print("1. Add Contact")
        print("2. View Contacts")
        print("3. Update Contact")
        print("4. Delete Contact")
        print("5. Logout")

        choice = input("Choose: ")

        if choice == "1":
            add_contact(user_id)
        elif choice == "2":
            view_contacts(user_id)
        elif choice == "3":
            update_contact(user_id)
        elif choice == "4":
            delete_contact(user_id)
        elif choice == "5":
            print("Logged out!")
            break
        else:
            print("Invalid choice!")


if __name__ == "__main__":
    while True:
        option = main_menu()

        if option == "1":
            register_user()
        elif option == "2":
            user_id = login_user()
            if user_id:
                contact_menu(user_id)
        elif option == "3":
            print("Exiting...")
            break
        else:
            print("Invalid choice!")
