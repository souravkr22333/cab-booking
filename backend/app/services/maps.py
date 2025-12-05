# Simplified maps service - in production, use Google Maps API
import math
from typing import Tuple

class MapService:
    @staticmethod
    def calculate_distance(origin: Tuple[float, float], destination: Tuple[float, float]) -> float:
        """Calculate distance between two points using Haversine formula"""
        lat1, lon1 = origin
        lat2, lon2 = destination
        
        R = 6371  # Earth radius in kilometers
        
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = (math.sin(dlat/2) * math.sin(dlat/2) +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon/2) * math.sin(dlon/2))
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c
        
        return distance
    
    @staticmethod
    def estimate_duration(distance_km: float) -> int:
        """Estimate travel time in minutes"""
        # Assume average speed of 30 km/h in city traffic
        average_speed_kmh = 30
        duration_hours = distance_km / average_speed_kmh
        return int(duration_hours * 60)