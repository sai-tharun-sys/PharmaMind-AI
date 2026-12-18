from getpass import getpass

from app.database.session import get_db
from app.models.user import User
from app.core.security import get_password_hash


def reset_researcher_password():

    username = "researcher02"

    password = getpass("Enter new researcher password: ")
    confirm_password = getpass("Confirm new password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    db = next(get_db())

    try:
        user = (
            db.query(User)
            .filter(User.username == username)
            .first()
        )

        if user is None:
            print("Researcher account not found.")
            return

        user.hashed_password = get_password_hash(password)

        db.commit()

        print("Password successfully reset!")
        print("Username:", user.username)
        print("Role:", user.role)
        print("Active:", user.is_active)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    reset_researcher_password()