
import bcrypt
import os 


def hash_password(plain_text_password):

    # TODO: Encode the password to bytes (bcrypt requires byte strings)
    password_bytes = plain_text_password.encode('utf-8')

    # TODO: Generate a salt using bcrypt.gensalt()
    salt = bcrypt.gensalt()

    # TODO: Hash the password using bcrypt.hashpw()
    hashed = bcrypt.hashpw(password_bytes, salt)

    # TODO: Decode the hash back to a string to store in a text file
    hashed_str = hashed.decode('utf-8')

    return hashed_str



def verify_password(plain_text_password, stored_hash):

    # TODO: Encode both the plaintext password and the stored hash to bytes
    password_bytes = plain_text_password.encode('utf-8')
    stored_hash_bytes = stored_hash.encode('utf-8')

    # TODO: Use bcrypt.checkpw() to verify the password
    # This function extracts the salt from the hash and compares
    is_valid = bcrypt.checkpw(password_bytes, stored_hash_bytes)

    return is_valid


USER_DATA_FILE = "users.txt"


def hash_password(plain_text_password):
    return bcrypt.hashpw(plain_text_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def register_user(username, password):

    # TODO: Check if the username already exists
    if os.path.exists("users.txt"):
        with open("users.txt", "r") as file:
            for line in file:
                stored_username, _ = line.strip().split(",", 1)
                if stored_username == username:
                    return False  # Username already exists

    # TODO: Hash the password
    hashed_pw = hash_password(password)

    # TODO: Append the new user to the file
    # Format: username,hashed_password
    with open("users.txt", "a") as file:
        file.write(f"{username},{hashed_pw}\n")

    return True

def user_exists(username):
    # TODO: Handle the case where the file doesn't exist yet
    if not os.path.exists("users.txt"):
        return False

    # TODO: Read the file and check each line for the username
    with open("users.txt", "r") as file:
        for line in file:
            stored_username, _ = line.strip().split(",", 1)
            if stored_username == username:
                return True

    return False

 

def verify_password(plain_text_password, stored_hash):
    return bcrypt.checkpw(
        plain_text_password.encode('utf-8'),
        stored_hash.encode('utf-8')
    )

def login_user(username, password):

    # TODO: Handle the case where no users are registered yet
    if not os.path.exists("users.txt"):
        return False

    # TODO: Search for the username in the file
    with open("users.txt", "r") as file:
        for line in file:
            stored_username, stored_hash = line.strip().split(",", 1)

            # TODO: If username matches, verify the password
            if stored_username == username:
                return verify_password(password, stored_hash)

    # TODO: If we reach here, the username was not found
    return False
 
def validate_username(username):
    # Example validation: username must be at least 3 characters and not contain commas
    if len(username) < 3:
        return False, "Username must be at least 3 characters long."
    if ',' in username:
        return False, "Username cannot contain commas."
    if user_exists(username):
        return False, "Username already exists."
    return True, ""

def validate_password(password):
    # Example validation: password must be at least 6 characters
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    return True, ""


def display_menu():
 """Displays the main menu options."""
 print("\n" + "="*50)
 print(" MULTI-DOMAIN INTELLIGENCE PLATFORM")
 print(" Secure Authentication System")
 print("="*50)
 print("\n[1] Register a new user")
 print("[2] Login")
 print("[3] Exit")
 print("-"*50)
def main():
    """Main program loop."""
    print("\nWelcome to the Week 7 Authentication System!")

    while True:
        display_menu()
        choice = input("\nPlease select an option (1-3): ").strip()

        if choice == '1':
            # Registration flow
            print("\n--- USER REGISTRATION ---")
            username = input("Enter a username: ").strip()

            # Validate username
            is_valid, error_msg = validate_username(username)
            if not is_valid:
                print(f"Error: {error_msg}")
                continue

            password = input("Enter a password: ").strip()

            # Validate password
            is_valid, error_msg = validate_password(password)
            if not is_valid:
                print(f"Error: {error_msg}")
                continue

            # Confirm password
            password_confirm = input("Confirm password: ").strip()
            if password != password_confirm:
                print("Error: Passwords do not match.")
                continue

            # Register the user
            register_user(username, password)

        elif choice == '2':
            # Login flow
            print("\n--- USER LOGIN ---")
            username = input("Enter your username: ").strip()
            password = input("Enter your password: ").strip()

            # Attempt login
            if login_user(username, password):
                print("\nYou are now logged in.")
                print("(In a real application, you would now access the dashboard.)")

            # Optional: Ask if they want to logout or exit
            input("\nPress Enter to return to main menu...")

        elif choice == '3':
            # Exit
            print("\nThank you for using the authentication system.")
            print("Exiting...")
            break

        else:
            print("\nError: Invalid option. Please select 1, 2, or 3.")

if __name__ == "__main__":
    main()


# %%
