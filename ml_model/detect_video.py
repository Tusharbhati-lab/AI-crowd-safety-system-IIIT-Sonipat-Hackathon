import cv2
import os
import json
import numpy as np

# Video and map bounds configuration
video_path = os.path.join(os.path.dirname(__file__), "sample_video1.mp4")
cap = cv2.VideoCapture(video_path)

# Define actual geographic bounds for your area (adjust these coordinates)
# These should match the real location of your video
MAP_BOUNDS = {
    'north': 17.387044,
    'south': 17.383044, 
    'east': 78.488671,
    'west': 78.484671
}

# Video frame dimensions (will be set after reading first frame)
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

total_frames = 0
detected_coords = []
crowd_density_map = {}

def pixel_to_gps(x, y):
    """Convert pixel coordinates to real GPS coordinates"""
    # Normalize pixel coordinates to 0-1 range
    norm_x = x / FRAME_WIDTH
    norm_y = y / FRAME_HEIGHT
    
    # Map to geographic coordinates
    lat = MAP_BOUNDS['south'] + (1 - norm_y) * (MAP_BOUNDS['north'] - MAP_BOUNDS['south'])
    lng = MAP_BOUNDS['west'] + norm_x * (MAP_BOUNDS['east'] - MAP_BOUNDS['west'])
    
    return lat, lng

def create_density_grid():
    """Create a density grid based on detection locations"""
    # Create a grid for density calculation
    grid_size = 20  # 20x20 grid
    density_grid = np.zeros((grid_size, grid_size))
    
    # Process all detections to create density map
    for coord in detected_coords:
        lat, lng = coord[0], coord[1]
        
        # Convert back to grid coordinates
        grid_x = int((lng - MAP_BOUNDS['west']) / (MAP_BOUNDS['east'] - MAP_BOUNDS['west']) * grid_size)
        grid_y = int((lat - MAP_BOUNDS['south']) / (MAP_BOUNDS['north'] - MAP_BOUNDS['south']) * grid_size)
        
        # Ensure within bounds
        grid_x = max(0, min(grid_size-1, grid_x))
        grid_y = max(0, min(grid_size-1, grid_y))
        
        density_grid[grid_y, grid_x] += 1
    
    return density_grid

while True:
    ret, frame = cap.read()
    if not ret:
        break
        
    total_frames += 1
    frame = cv2.resize(frame, (FRAME_WIDTH, FRAME_HEIGHT))
    
    # Detect people
    boxes, weights = hog.detectMultiScale(frame, winStride=(4, 4), padding=(8, 8))
    
    for (x, y, w, h) in boxes:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        
        # Convert detection center to GPS coordinates
        center_x = x + w // 2
        center_y = y + h // 2
        
        lat, lng = pixel_to_gps(center_x, center_y)
        
        # Add to detected coordinates with intensity based on confidence
        intensity = min(1.0, weights[len(detected_coords) % len(weights)] if len(weights) > 0 else 0.8)
        detected_coords.append([lat, lng, intensity])
    
    # Save debug frame
    debug_path = os.path.join(os.path.dirname(__file__), "debug_frames", f"frame_{total_frames}.jpg")
    cv2.imwrite(debug_path, frame)

cap.release()

# Create density-based heatmap
density_grid = create_density_grid()
max_density = np.max(density_grid)

# Generate emergency response data
emergency_zones = []
low_density_routes = []

for i in range(density_grid.shape[0]):
    for j in range(density_grid.shape[1]):
        density = density_grid[i, j]
        
        # Convert grid back to GPS
        lat = MAP_BOUNDS['south'] + (i / density_grid.shape[0]) * (MAP_BOUNDS['north'] - MAP_BOUNDS['south'])
        lng = MAP_BOUNDS['west'] + (j / density_grid.shape[1]) * (MAP_BOUNDS['east'] - MAP_BOUNDS['west'])
        
        # High density areas need emergency vehicles
        if density > max_density * 0.7:
            emergency_zones.append({
                "lat": lat,
                "lng": lng,
                "density": density,
                "priority": "HIGH",
                "vehicles_needed": min(5, int(density / 2))
            })
        
        # Low density areas for route suggestions
        elif density < max_density * 0.3:
            low_density_routes.append({
                "lat": lat,
                "lng": lng,
                "density": density,
                "route_type": "ALTERNATIVE"
            })

# Save comprehensive output
output_data = {
    "total_frames": total_frames,
    "total_people": len(detected_coords),
    "points": detected_coords,
    "emergency_zones": emergency_zones,
    "low_density_routes": low_density_routes,
    "crowd_analysis": {
        "max_density": int(max_density),
        "avg_density": float(np.mean(density_grid)),
        "high_risk_areas": len(emergency_zones),
        "safe_routes": len(low_density_routes)
    }
}

output_json_path = os.path.join(os.path.dirname(__file__), "detection_output.json")
with open(output_json_path, "w") as f:
    json.dump(output_data, f, indent=2)

print(f"Processed {total_frames} frames. Total people detected: {len(detected_coords)}")
print(f"Emergency zones identified: {len(emergency_zones)}")
print(f"Alternative routes available: {len(low_density_routes)}")

def generate_smart_routes(density_grid, emergency_zones):
    """Generate intelligent route suggestions avoiding high-density areas"""
    routes = []
    grid_size = density_grid.shape[0]
    
    # Find low-density corridors (for police routes)
    low_density_threshold = np.percentile(density_grid, 25)  # Bottom 25%
    
    # Create route corridors connecting low-density areas
    for i in range(0, grid_size-1, 3):  # Sample every 3 grid points
        for j in range(0, grid_size-1, 3):
            if density_grid[i, j] <= low_density_threshold:
                # Convert to GPS
                lat = MAP_BOUNDS['south'] + (i / grid_size) * (MAP_BOUNDS['north'] - MAP_BOUNDS['south'])
                lng = MAP_BOUNDS['west'] + (j / grid_size) * (MAP_BOUNDS['east'] - MAP_BOUNDS['west'])
                
                # Only add if not too close to emergency zones
                min_distance_to_emergency = min([
                    abs(lat - ez['lat']) + abs(lng - ez['lng']) 
                    for ez in emergency_zones
                ]) if emergency_zones else 1
                
                if min_distance_to_emergency > 0.0005:  # Maintain distance from emergencies
                    routes.append({
                        "lat": lat,
                        "lng": lng,
                        "density": float(density_grid[i, j]),
                        "route_type": "POLICE_CORRIDOR",
                        "priority": "MEDIUM" if density_grid[i, j] == 0 else "LOW"
                    })
    
    return routes[:8]  # Limit to 8 route points for clarity

# Update the main detection loop section:
# Replace the existing low_density_routes generation with:
low_density_routes = generate_smart_routes(density_grid, emergency_zones)
