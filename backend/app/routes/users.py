from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional

from ..database import get_db
from ..models import User, Driver, Ride, Review
from ..auth import get_current_active_user

router = APIRouter(prefix="/users", tags=["users"])

class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    phone: str
    role: str
    rating_avg: float

class DriverUpdate(BaseModel):
    vehicle_info: str
    license_plate: str
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None
    status: str

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "name": current_user.name,
        "phone": current_user.phone,
        "role": current_user.role,
        "rating_avg": current_user.rating_avg
    }

@router.put("/driver/status")
def update_driver_status(
    update_data: DriverUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "driver":
        raise HTTPException(status_code=403, detail="Only drivers can update status")
    
    driver = db.query(Driver).filter(Driver.user_id == current_user.id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver profile not found")
    
    driver.vehicle_info = update_data.vehicle_info
    driver.license_plate = update_data.license_plate
    driver.current_lat = update_data.current_lat
    driver.current_lng = update_data.current_lng
    driver.status = update_data.status
    
    db.commit()
    db.refresh(driver)
    
    return {"message": "Driver status updated successfully"}

@router.get("/rides")
def get_user_rides(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if current_user.role == "rider":
        rides = db.query(Ride).filter(Ride.rider_id == current_user.id).all()
    else:
        rides = db.query(Ride).filter(Ride.driver_id == current_user.id).all()
    
    return rides