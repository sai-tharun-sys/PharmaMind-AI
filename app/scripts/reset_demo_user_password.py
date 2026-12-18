from getpass import getpass

from pwdlib import PasswordHash

from app.database.connection import SessionLocal
from app.models.user import User


# Initialize the same password hashing system
# used by the existing application.
password_hash = PasswordHash.recommended()


# Username whose password we want to reset.
username = "researcher01"


# Ask for the new password without displaying it.
new_password = getpass("Enter your new password: ")

confirm_password = getpass("Confirm your new password: ")


# Validate the new password.
if len(new_password) < 12:
    raise ValueError(
        "Password must contain at least 12 characters."
    )

if new_password != confirm_password:
    raise ValueError("Passwords do not match.")


# Connect to PostgreSQL.
db = SessionLocal()

try:

    # Find the existing user.
    user = (
        db.query(User)
        .filter(User.username == username)
        .first()
    )

    # Stop if the account does not exist.
    if not user:
        raise ValueError(
            f"User '{username}' does not exist."
        )

    # Generate a secure password hash.
    hashed_password = password_hash.hash(new_password)

    # Update the existing user's password.
    user.hashed_password = hashed_password

    # Save the change to PostgreSQL.
    db.commit()

    print("\nPassword reset successfully!")
    print("Username:", user.username)
    print("User ID:", user.user_id)
    print("Role:", user.role)

    print("You can now log in with your new password.")

except Exception:

    db.rollback()
    raise

finally:

    db.close()