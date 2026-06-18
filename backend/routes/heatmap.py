# backend/routes/heatmap.py

from fastapi import APIRouter
import random

router = APIRouter()

# Define static coordinates for simulation
COORDINATES = [
    {"lat": 28.7041, "lng": 77.1025},  
    {"lat": 19.0760, "lng": 72.8777},  
    {"lat": 22.5726, "lng": 88.3639},  
    {"lat": 13.0827, "lng": 80.2707},  
    {"lat": 23.0225, "lng": 72.5714},  
]

@router.get("/heatmap")
def get_heatmap_data():
    # Simulate total people detected (replace this with real count later)
    total_people = 42

    heatmap_data = []
    remaining = total_people

    for i, coord in enumerate(COORDINATES):
        if i == len(COORDINATES) - 1:
            count = remaining  # remaining people
        else:
            count = random.randint(0, remaining)
            remaining -= count

        heatmap_data.append({
            "lat": coord["lat"],
            "lng": coord["lng"],
            "count": count
        })

    return {"heatmap": heatmap_data}
