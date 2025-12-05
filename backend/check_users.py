from app.database import get_db
from app.models import User
from sqlmodel import Session

def check_users():
    db = next(get_db())
    users = db.query(User).all()
    print("Users in database:")
    for user in users:
        print(f"ID: {user.id}, Email: {user.email}, Name: {user.name}, Role: {user.role}")

if __name__ == "__main__":
    check_users()
