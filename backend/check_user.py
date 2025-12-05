from app.database import get_db
from app.models import User
from sqlmodel import Session

db = next(get_db())
user = db.query(User).filter(User.email == "test5@example.com").first()
if user:
    print(f"User found: {user.email}, password hash: {user.password[:20]}...")
else:
    print("User not found")
