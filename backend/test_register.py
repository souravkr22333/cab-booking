from app.database import get_db
from app.models import User, Driver
from app.auth import get_password_hash, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from datetime import timedelta
from sqlmodel import Session
from sqlalchemy.orm import Session as SQLSession

# Simulate the register function
def test_register():
    db = next(get_db())
    user_data = {
        "email": "test@example.com",
        "password": "password123",
        "name": "Test User",
        "phone": "1234567890",
        "role": "rider"
    }

    print("Checking if user exists...")
    existing_user = db.query(User).filter(User.email == user_data["email"]).first()
    if existing_user:
        print("User already exists")
        return

    print("Creating user...")
    hashed_password = get_password_hash(user_data["password"])
    user = User(
        email=user_data["email"],
        password=hashed_password,
        name=user_data["name"],
        phone=user_data["phone"],
        role=user_data["role"],
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"User created: {user.id}")

    # If driver, create driver profile
    if user_data["role"] == "driver":
        print("Creating driver profile...")
        driver = Driver(
            user_id=user.id,
            vehicle_info="",
            license_plate="",
            verified=False
        )
        db.add(driver)
        db.commit()
        print("Driver created")

    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )

    print(f"Token created: {access_token[:20]}...")

if __name__ == "__main__":
    test_register()
