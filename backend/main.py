from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from routes.detection import router as detection_router
from routes.heatmap import router as heatmap_router
import json
import asyncio
from typing import List

app = FastAPI()

# Store active WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast_alert(self, alert_data: dict):
        message = json.dumps(alert_data)
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove stale connections
                self.active_connections.remove(connection)

manager = ConnectionManager()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.websocket("/ws/alerts")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and listen for any messages
            data = await websocket.receive_text()
            # Echo back for testing
            await manager.send_personal_message(f"Received: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Function to trigger critical alerts
async def trigger_critical_alert(crowd_data):
    if crowd_data.get("max_density", 0) > 20:
        alert = {
            "type": "CRITICAL_CROWD_ALERT",
            "timestamp": "2025-05-29T06:11:00Z",
            "severity": "HIGH",
            "location": "Main Festival Area",
            "crowd_density": crowd_data.get("max_density"),
            "emergency_zones": len(crowd_data.get("emergency_zones", [])),
            "recommended_actions": [
                "Deploy additional police units to high-density areas",
                "Activate crowd dispersal protocols",
                "Redirect foot traffic via safe green routes",
                "Prepare emergency evacuation if needed"
            ],
            "safe_routes_available": len(crowd_data.get("low_density_routes", [])),
            "response_required": True
        }
        
        await manager.broadcast_alert(alert)

# Include routers
app.include_router(detection_router)
app.include_router(heatmap_router)

@app.get("/")
def root():
    return {"message": "CrowdGuard AI - Emergency Response System Online"}

# Test endpoint to trigger alerts
@app.post("/trigger-alert")
async def manual_alert_trigger():
    test_alert = {
        "type": "TEST_ALERT",
        "message": "Manual alert test - System operational",
        "timestamp": "2025-05-29T06:11:00Z"
    }
    await manager.broadcast_alert(test_alert)
    return {"status": "Alert broadcasted"}
