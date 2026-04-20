from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import List, Dict
import json
import asyncio
import random
from datetime import datetime
from app.services.ai_service import ai_service

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.user_zones: Dict[str, str] = {}
        self.user_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str = None):
        await websocket.accept()
        self.active_connections.append(websocket)
        if user_id:
            self.user_zones[user_id] = user_id
            self.user_connections[user_id] = websocket

    def disconnect(self, websocket: WebSocket, user_id: str = None):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if user_id and user_id in self.user_zones:
            del self.user_zones[user_id]
        if user_id and user_id in self.user_connections:
            del self.user_connections[user_id]

    async def broadcast(self, message: dict):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                disconnected.append(connection)

        for conn in disconnected:
            self.disconnect(conn)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        try:
            await websocket.send_json(message)
        except Exception:
            self.disconnect(websocket)

    async def send_to_user(self, user_id: str, message: dict):
        if user_id in self.user_connections:
            try:
                await self.user_connections[user_id].send_json(message)
            except Exception:
                self.disconnect(None, user_id)

    def get_active_users(self):
        return len(self.active_connections)

manager = ConnectionManager()

# Simulated stadium zones with crowd data
stadium_zones = {
    "north_concourse": {"users": 0, "capacity": 500, "heatmap": []},
    "south_concourse": {"users": 0, "capacity": 500, "heatmap": []},
    "east_stands": {"users": 0, "capacity": 2000, "heatmap": []},
    "west_stands": {"users": 0, "capacity": 2000, "heatmap": []},
    "main_food_court": {"users": 0, "capacity": 300, "heatmap": []},
    "merch_plaza": {"users": 0, "capacity": 200, "heatmap": []},
}

# ============ FEATURE 1: LIVE CROWD PULSE WEBSOCKET ============

@router.websocket("/ws/crowd-pulse")
async def websocket_crowd_pulse(websocket: WebSocket, user_id: str = Query(None)):
    """Real-time crowd pulse with congestion scores, mood, and bottlenecks"""
    await manager.connect(websocket, user_id)
    try:
        while True:
            # Update zone users with realistic movement
            for zone, data in stadium_zones.items():
                # Sync with AI service
                if zone in ai_service.stadium_zones:
                    ai_service.stadium_zones[zone]["current_users"] = max(0, min(
                        data["capacity"], 
                        data["users"] + random.randint(-20, 30)
                    ))
                    data["users"] = ai_service.stadium_zones[zone]["current_users"]
                else:
                    data["users"] = max(0, min(data["capacity"], data["users"] + random.randint(-20, 30)))

                # Generate heatmap points
                heatmap_points = []
                for _ in range(max(1, data["users"] // 100)):
                    heatmap_points.append({
                        "x": random.uniform(0, 100),
                        "y": random.uniform(0, 100),
                        "intensity": random.uniform(0.3, 1.0)
                    })
                data["heatmap"] = heatmap_points

            # Build comprehensive crowd pulse
            total_users = sum(z["users"] for z in stadium_zones.values())
            total_capacity = sum(z["capacity"] for z in stadium_zones.values())
            overall_density = total_users / total_capacity if total_capacity > 0 else 0
            
            # Calculate overall mood
            overall_mood = sum(
                ai_service.calculate_crowd_mood(z) for z in stadium_zones.keys()
            ) / len(stadium_zones)

            # Build zone details
            zones_detail = {}
            for zone_id, data in stadium_zones.items():
                density = data["users"] / data["capacity"] if data["capacity"] > 0 else 0
                mood = ai_service.calculate_crowd_mood(zone_id)
                
                if density < 0.3:
                    congestion = "Low"
                elif density < 0.6:
                    congestion = "Medium"
                elif density < 0.85:
                    congestion = "High"
                else:
                    congestion = "Critical"
                
                zones_detail[zone_id] = {
                    "zone_id": zone_id,
                    "name": zone_id.replace("_", " ").title(),
                    "capacity": data["capacity"],
                    "current_users": data["users"],
                    "density": round(density, 2),
                    "congestion_level": congestion,
                    "mood_score": round(mood, 1),
                    "hotspots": data["heatmap"],
                    "gates": ai_service.stadium_zones.get(zone_id, {}).get("gates", []),
                    "facilities": ai_service.stadium_zones.get(zone_id, {}).get("facilities", {})
                }

            # Generate alerts
            alerts = []
            for zone_id, detail in zones_detail.items():
                if detail["density"] > 0.9:
                    alerts.append({
                        "id": f"alert-{zone_id}-critical",
                        "severity": "critical",
                        "zone": zone_id,
                        "type": "capacity",
                        "message": f"{detail['name']}: CRITICAL CAPACITY ({int(detail['density']*100)}%)",
                        "timestamp": datetime.now().isoformat()
                    })
                elif detail["density"] > 0.75:
                    alerts.append({
                        "id": f"alert-{zone_id}-high",
                        "severity": "high",
                        "zone": zone_id,
                        "type": "congestion",
                        "message": f"{detail['name']}: High congestion ({int(detail['density']*100)}%). Consider alternative routes.",
                        "timestamp": datetime.now().isoformat()
                    })

            # Predict bottlenecks (5-15 min)
            predicted_bottlenecks = []
            if overall_density > 0.5:
                for zone_id, detail in zones_detail.items():
                    if detail["density"] > 0.6:
                        predicted_bottlenecks.append({
                            "zone": zone_id,
                            "eta_minutes": random.randint(5, 15),
                            "severity": "high" if detail["density"] > 0.8 else "medium",
                            "current_density": detail["density"]
                        })

            crowd_pulse = {
                "type": "CROWD_PULSE",
                "timestamp": datetime.now().isoformat(),
                "total_active_users": manager.get_active_users(),
                "total_stadium_users": total_users,
                "total_capacity": total_capacity,
                "overall_density": round(overall_density, 2),
                "overall_mood": round(overall_mood, 1),
                "zones": zones_detail,
                "alerts": alerts,
                "predicted_bottlenecks": predicted_bottlenecks,
                "low_congestion_areas": [
                    {"zone": z["zone_id"], "name": z["name"], "density": z["density"]}
                    for z in zones_detail.values() if z["density"] < 0.3
                ],
                "busy_gates": [
                    {"gate": g, "zone": z["zone_id"]}
                    for z in zones_detail.values() 
                    for g in z.get("gates", [])
                    if z["density"] > 0.7
                ],
                "safe_exit_zones": [
                    {"zone": z["zone_id"], "name": z["name"], "density": z["density"]}
                    for z in zones_detail.values() if z["density"] < 0.4
                ]
            }

            await manager.broadcast(crowd_pulse)
            await asyncio.sleep(2)

    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)

# ============ FEATURE 7: STAFF HEATMAP WEBSOCKET ============

@router.websocket("/ws/heatmap")
async def websocket_heatmap(websocket: WebSocket, zone_id: str = Query(None)):
    """Zone-specific heatmap for staff"""
    await manager.connect(websocket, zone_id)
    try:
        while True:
            if zone_id:
                zone_data = stadium_zones.get(zone_id, {})
                heatmap_message = {
                    "type": "HEATMAP_UPDATE",
                    "zone_id": zone_id,
                    "timestamp": datetime.now().isoformat(),
                    "density": zone_data.get("users", 0) / zone_data.get("capacity", 1) if zone_data else 0,
                    "hotspots": zone_data.get("heatmap", []),
                    "user_count": zone_data.get("users", 0),
                    "capacity": zone_data.get("capacity", 0),
                    "mood_score": ai_service.calculate_crowd_mood(zone_id)
                }
            else:
                # Send all zones heatmap
                all_zones = {}
                for zid, zdata in stadium_zones.items():
                    density = zdata["users"] / zdata["capacity"] if zdata["capacity"] > 0 else 0
                    all_zones[zid] = {
                        "density": density,
                        "users": zdata["users"],
                        "capacity": zdata["capacity"],
                        "hotspots": zdata["heatmap"],
                        "mood_score": ai_service.calculate_crowd_mood(zid)
                    }
                heatmap_message = {
                    "type": "FULL_HEATMAP",
                    "timestamp": datetime.now().isoformat(),
                    "zones": all_zones
                }

            await manager.send_personal_message(heatmap_message, websocket)
            await asyncio.sleep(1)

    except WebSocketDisconnect:
        manager.disconnect(websocket, zone_id)

# ============ STAFF ALERTS WEBSOCKET ============

@router.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    """Critical alerts for staff dashboard"""
    await manager.connect(websocket)
    try:
        while True:
            alerts = generate_staff_alerts()

            alert_message = {
                "type": "ALERT_UPDATE",
                "timestamp": datetime.now().isoformat(),
                "alerts": alerts,
                "critical_zones": [zone for zone, data in stadium_zones.items()
                                 if data["users"] / data["capacity"] > 0.85],
                "queue_buildups": detect_queue_buildups(),
                "restroom_overload": detect_restroom_overload(),
                "blocked_corridors": detect_blocked_corridors(),
                "emergency_surge": any(
                    data["users"] / data["capacity"] > 0.9 
                    for data in stadium_zones.values()
                )
            }

            await manager.broadcast(alert_message)
            await asyncio.sleep(5)

    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ============ FEATURE 2 & 4: PERSONAL RECOMMENDATIONS WEBSOCKET ============

@router.websocket("/ws/personal/{user_id}")
async def websocket_personal(websocket: WebSocket, user_id: str):
    """Personalized smart recommendations for user"""
    await manager.connect(websocket, user_id)
    try:
        while True:
            # Get user's current zone from connection
            user_zone = manager.user_zones.get(user_id, "north_concourse")
            zone_data = stadium_zones.get(user_zone, {"users": 100, "capacity": 500})
            density = zone_data["users"] / zone_data["capacity"] if zone_data["capacity"] > 0 else 0.2
            
            # Get smart recommendation
            recommendation = ai_service.get_smart_assistant_recommendation(
                user_id=user_id,
                current_location=[random.uniform(20, 80), random.uniform(20, 80)],
                time_constraint="before_kickoff" if random.random() > 0.5 else None
            )
            
            # Get exit strategy
            exit_strategy = ai_service.recommend_exit_strategy(
                current_location=(50, 50),
                zone_id=user_zone,
                crowd_density=density
            )

            personal_message = {
                "type": "PERSONAL_RECOMMENDATION",
                "user_id": user_id,
                "timestamp": datetime.now().isoformat(),
                "current_zone": user_zone,
                "recommendation": {
                    "type": recommendation.recommendation_type.value,
                    "message": recommendation.message,
                    "action": recommendation.action,
                    "wait_time": recommendation.wait_time_minutes,
                    "route": recommendation.route,
                    "reward_points": recommendation.reward_points
                },
                "exit_strategy": exit_strategy,
                "seat_info": ai_service.get_seat_aware_info("205", "12", "A") if random.random() > 0.5 else None,
                "queue_options": {
                    "restroom": ai_service.get_queue_hopping_recommendation(
                        user_id, "restroom", [50, 50]
                    ).dict() if random.random() > 0.3 else None,
                    "food": ai_service.get_queue_hopping_recommendation(
                        user_id, "food", [50, 50]
                    ).dict() if random.random() > 0.5 else None
                }
            }

            await manager.send_personal_message(personal_message, websocket)
            await asyncio.sleep(10)

    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)

# ============ FEATURE 5: GROUP SYNC WEBSOCKET ============

@router.websocket("/ws/group/{group_id}")
async def websocket_group(websocket: WebSocket, group_id: str):
    """Real-time group location sync"""
    await manager.connect(websocket)
    try:
        while True:
            # Simulate member locations
            member_locations = {
                f"member_{i}": {
                    "x": random.uniform(20, 80),
                    "y": random.uniform(20, 80),
                    "zone": random.choice(list(stadium_zones.keys()))
                }
                for i in range(1, 4)
            }
            
            group_sync = ai_service.get_group_sync(group_id, member_locations)
            
            group_message = {
                "type": "GROUP_SYNC",
                "group_id": group_id,
                "timestamp": datetime.now().isoformat(),
                "status": group_sync.status,
                "meeting_point": group_sync.meeting_point,
                "members": [
                    {
                        "user_id": m["user_id"],
                        "name": m.get("name", m["user_id"]),
                        "location": member_locations.get(m["user_id"]),
                        "eta_to_meeting": random.randint(1, 10) if group_sync.eta_to_meeting else None
                    }
                    for m in group_sync.members
                ],
                "eta_to_meeting": group_sync.eta_to_meeting
            }

            await manager.send_personal_message(group_message, websocket)
            await asyncio.sleep(3)

    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ============ FEATURE 9: DIGITAL TWIN WEBSOCKET ============

@router.websocket("/ws/digital-twin")
async def websocket_digital_twin(websocket: WebSocket):
    """Live digital twin data with moving agents"""
    await manager.connect(websocket)
    try:
        while True:
            # Generate moving agents
            agents = []
            for i in range(200):
                zone = random.choice(list(stadium_zones.keys()))
                agents.append({
                    "id": f"agent-{i}",
                    "x": random.uniform(10, 90),
                    "y": random.uniform(10, 90),
                    "zone": zone,
                    "speed": random.uniform(0.5, 2.0),
                    "state": random.choice(["walking", "waiting", "standing"])
                })
            
            # Get hotspots
            hotspots = []
            for zone_id, data in stadium_zones.items():
                density = data["users"] / data["capacity"] if data["capacity"] > 0 else 0
                if density > 0.5:
                    for _ in range(int(density * 10)):
                        hotspots.append({
                            "x": random.uniform(20, 80),
                            "y": random.uniform(20, 80),
                            "zone": zone_id,
                            "intensity": density
                        })

            twin_message = {
                "type": "DIGITAL_TWIN_UPDATE",
                "timestamp": datetime.now().isoformat(),
                "agents": agents,
                "hotspots": hotspots,
                "zones": {
                    zid: {
                        "density": data["users"] / data["capacity"] if data["capacity"] > 0 else 0,
                        "users": data["users"],
                        "capacity": data["capacity"]
                    }
                    for zid, data in stadium_zones.items()
                },
                "facilities": {
                    "restrooms": [
                        {"id": f["id"], "name": f["name"], "x": f["x"], "y": f["y"], "queue": f.get("current_queue", 0)}
                        for f in ai_service.facilities.get("restrooms", [])
                    ],
                    "food": [
                        {"id": f["id"], "name": f["name"], "x": f["x"], "y": f["y"], "queue": f.get("current_queue", 0)}
                        for f in ai_service.facilities.get("food", [])
                    ]
                }
            }

            await manager.send_personal_message(twin_message, websocket)
            await asyncio.sleep(1)

    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ============ HELPER FUNCTIONS ============

def generate_staff_alerts():
    alerts = []
    for zone, data in stadium_zones.items():
        density = data["users"] / data["capacity"]

        if density > 0.9:
            alerts.append({
                "id": f"alert-{zone}-critical",
                "type": "capacity",
                "severity": "critical",
                "zone": zone,
                "message": f"{zone.replace('_', ' ').title()}: CRITICAL CAPACITY (90%+). Emergency procedures active.",
                "timestamp": datetime.now().isoformat(),
                "action_required": True
            })
        elif density > 0.75:
            alerts.append({
                "id": f"alert-{zone}-high",
                "type": "crowd",
                "severity": "high",
                "zone": zone,
                "message": f"{zone.replace('_', ' ').title()}: High congestion (75%+). Consider alternative routes.",
                "timestamp": datetime.now().isoformat(),
                "action_required": False
            })
        elif density > 0.6:
            alerts.append({
                "id": f"alert-{zone}-medium",
                "type": "crowd",
                "severity": "medium",
                "zone": zone,
                "message": f"{zone.replace('_', ' ').title()}: Moderate crowding (60%+).",
                "timestamp": datetime.now().isoformat(),
                "action_required": False
            })

    return alerts

def detect_queue_buildups():
    buildups = []
    for f in ai_service.facilities.get("food", []) + ai_service.facilities.get("restrooms", []):
        queue = f.get("current_queue", 0)
        if queue > 10:
            buildups.append({
                "facility_id": f["id"],
                "facility_name": f["name"],
                "zone": f["zone"],
                "queue_length": queue,
                "wait_time": queue * 2
            })
    return buildups

def detect_restroom_overload():
    overload = []
    for r in ai_service.facilities.get("restrooms", []):
        queue = r.get("current_queue", 0)
        capacity = r.get("capacity", 20)
        if queue > capacity * 0.8:
            overload.append({
                "restroom_id": r["id"],
                "name": r["name"],
                "zone": r["zone"],
                "utilization": round(queue / capacity, 2)
            })
    return overload

def detect_blocked_corridors():
    # Simulate detection (10% chance)
    if random.random() < 0.1:
        return [{"corridor": "South Wing Sec 12", "status": "blocked", "action": "redirect_flow"}]
    return []
