from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey 

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    email: str = Field(unique=True, index=True)
    password: str
    name: str
    phone: str
    role: str  # 'rider' or 'driver'
    profile_pic: Optional[str] = None
    rating_avg: float = Field(default=0.0)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    rides_as_rider: List["Ride"] = Relationship(back_populates="rider", sa_relationship_kwargs={"foreign_keys": "Ride.rider_id"})
    rides_as_driver: List["Ride"] = Relationship(back_populates="driver", sa_relationship_kwargs={"foreign_keys": "Ride.driver_id"})
    reviews_given: List["Review"] = Relationship(back_populates="rater", sa_relationship_kwargs={"foreign_keys": "Review.rater_id"})
    reviews_received: List["Review"] = Relationship(back_populates="rated", sa_relationship_kwargs={"foreign_keys": "Review.rated_id"})
    driver_profile: Optional["Driver"] = Relationship(back_populates="user")

class Driver(SQLModel, table=True):
    __tablename__ = "drivers"

    user_id: int = Field(foreign_key="users.id", primary_key=True)
    vehicle_info: str
    license_plate: str
    verified: bool = Field(default=False)
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    status: str = Field(default="offline")  # 'active', 'offline', 'on_ride'

    user: User = Relationship(back_populates="driver_profile")
class Ride(SQLModel, table=True):
    __tablename__ = "rides"

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    rider_id: int = Field(foreign_key="users.id")
    driver_id: Optional[int] = Field(default=None, foreign_key="users.id")

    # Location coordinates (simplified without PostGIS)
    pickup_lat: float
    pickup_lng: float
    dropoff_lat: float
    dropoff_lng: float
    pickup_address: str
    dropoff_address: str

    status: str = Field(default="requested")  # requested, accepted, in_progress, completed, cancelled
    fare_estimate: float
    fare_actual: Optional[float] = None
    distance_meters: float
    duration_secs: int

    created_at: datetime = Field(default_factory=datetime.utcnow)
    accepted_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    # Relationships
    rider: "User" = Relationship(back_populates="rides_as_rider", sa_relationship_kwargs={"foreign_keys": "Ride.rider_id"})
    driver: Optional["User"] = Relationship(back_populates="rides_as_driver", sa_relationship_kwargs={"foreign_keys": "Ride.driver_id"})
    payment: Optional["Payment"] = Relationship(back_populates="ride", sa_relationship_kwargs={"uselist": False})
    review: Optional["Review"] = Relationship(back_populates="ride", sa_relationship_kwargs={"uselist": False})

class Payment(SQLModel, table=True):
    __tablename__ = "payments"

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    ride_id: int = Field(foreign_key="rides.id")
    stripe_payment_intent_id: Optional[str] = None
    amount: float
    status: str = Field(default="pending")  # pending, completed, failed, refunded

    ride: Ride = Relationship(back_populates="payment")

class Review(SQLModel, table=True):
    __tablename__ = "reviews"

    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    ride_id: int = Field(foreign_key="rides.id")
    rater_id: int = Field(foreign_key="users.id")
    rated_id: int = Field(foreign_key="users.id")
    rating: int  # 1-5
    comment: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    ride: Ride = Relationship(back_populates="review")
    rater: User = Relationship(back_populates="reviews_given", sa_relationship_kwargs={"foreign_keys": "Review.rater_id"})
    rated: User = Relationship(back_populates="reviews_received", sa_relationship_kwargs={"foreign_keys": "Review.rated_id"})
