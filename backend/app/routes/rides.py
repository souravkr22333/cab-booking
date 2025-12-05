from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import math

from ..database import get_db
from ..models import User, Ride, Driver, Payment, Review
from ..auth import get_current_active_user

router = APIRouter(prefix="/rides", tags=["rides"])

class Location(BaseModel):
    lat: float
    lng: float

class RideRequest(BaseModel):
    pickup_lat: float
    pickup_lng: float
    dropoff_lat: float
    dropoff_lng: float
    pickup_address: str
    dropoff_address: str

class RideEstimate(BaseModel):
    distance_km: float
    duration_min: int
    fare_estimate: float

class RideStatusUpdate(BaseModel):
    status: str  # accepted, in_progress, completed, cancelled

def calculate_distance(lat1, lng1, lat2, lng2):
    # Simplified distance calculation (Haversine formula)
    R = 6371  # Earth radius in km
    
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    
    a = (math.sin(dlat/2) * math.sin(dlat/2) +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlng/2) * math.sin(dlng/2))
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

def calculate_fare(distance_km, duration_min):
    base_fare = 2.5
    distance_rate = 1.5  # per km
    time_rate = 0.2  # per minute
    
    return base_fare + (distance_km * distance_rate) + (duration_min * time_rate)

@router.post("/estimate", response_model=RideEstimate)
def get_ride_estimate(
    request: RideRequest,
    db: Session = Depends(get_db)
):
    # Calculate distance and duration
    distance_km = calculate_distance(
        request.pickup_lat, request.pickup_lng,
        request.dropoff_lat, request.dropoff_lng
    )
    
    # Estimate duration (simplified: 2 min per km + 5 min base)
    duration_min = int((distance_km * 2) + 5)
    
    # Calculate fare
    fare_estimate = calculate_fare(distance_km, duration_min)
    
    return RideEstimate(
        distance_km=round(distance_km, 2),
        duration_min=duration_min,
        fare_estimate=round(fare_estimate, 2)
    )

@router.post("/request")
def request_ride(
    request: RideRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "rider":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only riders can request rides"
        )
    
    # Get fare estimate
    estimate = get_ride_estimate(request, db)
    
    # Find available drivers nearby (simplified)
    available_drivers = db.query(Driver).filter(
        Driver.status == "active",
        Driver.verified == True
    ).all()
    
    # Create ride request
    ride = Ride(
        rider_id=current_user.id,
        pickup_lat=request.pickup_lat,
        pickup_lng=request.pickup_lng,
        dropoff_lat=request.dropoff_lat,
        dropoff_lng=request.dropoff_lng,
        pickup_address=request.pickup_address,
        dropoff_address=request.dropoff_address,
        fare_estimate=estimate.fare_estimate,
        distance_meters=estimate.distance_km * 1000,
        duration_secs=estimate.duration_min * 60
    )
    
    db.add(ride)
    db.commit()
    db.refresh(ride)
    
    # Create pending payment
    payment = Payment(
        ride_id=ride.id,
        amount=estimate.fare_estimate,
        status="pending"
    )
    db.add(payment)
    db.commit()
    
    return {
        "ride_id": ride.id,
        "status": ride.status,
        "fare_estimate": ride.fare_estimate,
        "available_drivers": len(available_drivers)
    }

@router.get("/{ride_id}/status")
def get_ride_status(
    ride_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ride not found"
        )
    
    # Check if user is authorized to view this ride
    if current_user.role == "rider" and ride.rider_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this ride"
        )
    elif current_user.role == "driver" and ride.driver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this ride"
        )
    
    return ride

@router.put("/{ride_id}/status")
def update_ride_status(
    ride_id: int,
    status_update: RideStatusUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "driver":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only drivers can update ride status"
        )
    
    ride = db.query(Ride).filter(Ride.id == ride_id).first()
    if not ride:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ride not found"
        )
    
    if ride.driver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this ride"
        )
    
    # Update ride status and timestamps
    ride.status = status_update.status
    
    if status_update.status == "accepted" and not ride.accepted_at:
        ride.accepted_at = datetime.utcnow()
    elif status_update.status == "in_progress" and not ride.started_at:
        ride.started_at = datetime.utcnow()
    elif status_update.status == "completed" and not ride.completed_at:
        ride.completed_at = datetime.utcnow()
        ride.fare_actual = ride.fare_estimate
    
    db.commit()
    db.refresh(ride)
    
    return ride