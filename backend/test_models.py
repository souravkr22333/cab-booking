from app.database import engine, get_db
from app.models import User, Driver
from sqlmodel import Session

# Test creating tables
from sqlmodel import SQLModel
SQLModel.metadata.create_all(bind=engine)

# Test creating a user
with Session(engine) as session:
    user = User(
        email="test@example.com",
        password="hashedpassword",
        name="Test User",
        phone="1234567890",
        role="rider"
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    print(f"User created: {user.id}, {user.email}")

    # Test creating driver if role is driver
    if user.role == "driver":
        driver = Driver(
            user_id=user.id,
            vehicle_info="Test Vehicle",
            license_plate="ABC123"
        )
        session.add(driver)
        session.commit()
        print("Driver created")

print("Models test passed")
