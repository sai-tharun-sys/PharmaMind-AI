from getpass import getpass

from pwdlib import PasswordHash

from app.database.connection import (
    Base,
    engine,
    SessionLocal
)

from app.models.user import User


# Initialize secure password hashing
password_hash = PasswordHash.recommended()


# Create database tables if necessary
Base.metadata.create_all(bind=engine)


# Ask for username
username = input("Enter username: ").strip()


# Ask for password without displaying it
password = getpass("Enter password: ")

confirm_password = getpass("Confirm password: ")


# Validate input
if not username:
    raise ValueError("Username cannot be empty.")

if len(password) < 12:
    raise ValueError("Use a password containing at least 12 characters.")

if password != confirm_password:
    raise ValueError("Passwords do not match.")


# Create database session
db = SessionLocal()

try:

    # Check whether user already exists
    existing_user = (
        db.query(User)
        .filter(User.username == username)
        .first()
    )

    if existing_user:

        print("User already exists.")

    else:

        # Hash the password
        hashed_password = password_hash.hash(password)

        # Create new researcher account
        new_user = User(
            username=username,
            hashed_password=hashed_password,
            role="researcher",
            is_active=True
        )

        # Save to PostgreSQL
        db.add(new_user)

        db.commit()

        print("\nUser created successfully!")

        print("Username:", username)

        print("Role: researcher")

        print("Password stored securely as a hash.")

finally:

    db.close()