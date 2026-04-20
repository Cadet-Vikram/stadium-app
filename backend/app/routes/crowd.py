from fastapi import APIRouter, HTTPException
from app.models.crowd import (
    UserLocation, PredictionInput, PredictionOutput, EmergencyRequest, 
    VoiceRequest, VoiceResponse, RewardPoints, SmartAssistantInput,
    SmartAssistantOutput, QueueHoppingInput, QueueHoppingOutput,
    TicketLink, UserProfile, GroupCreate, GroupSync, MeetMeHere,
    ExitStrategyInput, ExitStrategyOutput, BroadcastCreate, BroadcastResponse,
    FoodPrediction, LostPersonAlert, SOSBeacon, SOSResponse, AccessibilityLevel
)
from app.services.ai_service import ai_service
import random
from datetime import datetime
from typing import Dict

router = APIRouter()

# In-memory storage (would be database in production)
user_states: Dict[str, UserLocation] = {}
user_profiles: Dict[str, UserProfile] = {}
reward_points: Dict[str, int] = {}

# ============ CORE CROWD ENDPOINTS ============

@router.post("/location", response_model=dict)
async def update_location(location: UserLocation):
    user_states[location.user_id] = location
    return {"status": "success", "message": f"Location updated for {location.user_id}"}

@router.get("/density/{location_id}")
async def get_density(location_id: str):
    mock_density = random.uniform(0, 1)
    level = "Low" if mock_density < 0.3 else "Medium" if mock_density < 0.7 else "High"
    mood_score = ai_service._calculate_mood_score(mock_density, random.randint(0, 10))
    
    return {
        "location_id": location_id,
        "density_score": mock_density,
        "user_count": len(user_states),
        "congestion_level": level,
        "mood_score": mood_score
    }

@router.post("/predict", response_model=PredictionOutput)
async def predict_crowd(data: PredictionInput):
    prediction = ai_service.predict_congestion(
        data.time_of_day, 
        data.current_users,
        zone_id=data.zone_id
    )
    return prediction

# ============ EMERGENCY ENDPOINT ============

@router.post("/emergency")
async def handle_emergency(data: EmergencyRequest):
    tracking_id = f"SOS-{random.randint(1000, 9999)}"
    return {
        "status": "dispatched",
        "tracking_id": tracking_id,
        "eta": f"{random.randint(2, 5)} mins",
        "responders": ["medical_team_1", "security_2"],
        "instructions": "Stay at your location. Help is on the way."
    }

# ============ VOICE AI ============

@router.post("/voice-ai", response_model=VoiceResponse)
async def voice_assistant(data: VoiceRequest):
    # Get user context for better responses
    user_profile = user_profiles.get(data.user_id)
    context = None
    if user_profile and user_profile.linked_ticket:
        context = {
            "section": user_profile.linked_ticket.get("section"),
            "zone_id": user_states.get(data.user_id).zone_id if data.user_id in user_states else None
        }
    
    response = await ai_service.get_ai_response(data.query, context)
    return response

# ============ REWARDS ============

@router.post("/rewards")
async def add_rewards(data: RewardPoints):
    current = reward_points.get(data.user_id, 0)
    reward_points[data.user_id] = current + data.points
    return {"status": "success", "total_points": reward_points[data.user_id]}

@router.get("/rewards/{user_id}")
async def get_rewards(user_id: str):
    points = reward_points.get(user_id, 0)
    tier = "bronze" if points < 100 else "silver" if points < 500 else "gold" if points < 1000 else "platinum"
    return {
        "user_id": user_id,
        "total_points": points,
        "tier": tier,
        "recent_rewards": [
            {"points": 50, "reason": "Followed AI reroute suggestion", "timestamp": datetime.now().isoformat()},
            {"points": 25, "reason": "Used Queue Hopping", "timestamp": datetime.now().isoformat()}
        ]
    }

# ============ FEATURE 1: LIVE CROWD PULSE ============

@router.get("/crowd-pulse")
async def get_crowd_pulse():
    """Get venue-wide congestion score updated every few seconds"""
    total_users = sum(zone["current_users"] for zone in ai_service.stadium_zones.values())
    total_capacity = sum(zone["capacity"] for zone in ai_service.stadium_zones.values())
    overall_density = total_users / total_capacity if total_capacity > 0 else 0
    
    # Calculate overall mood
    overall_mood = sum(ai_service.calculate_crowd_mood(z) for z in ai_service.stadium_zones.keys()) / len(ai_service.stadium_zones)
    
    zones_data = {}
    for zone_id, zone in ai_service.stadium_zones.items():
        density = zone["current_users"] / zone["capacity"] if zone["capacity"] > 0 else 0
        mood = ai_service.calculate_crowd_mood(zone_id)
        
        # Determine congestion level
        if density < 0.3:
            congestion = "Low"
        elif density < 0.6:
            congestion = "Medium"
        elif density < 0.85:
            congestion = "High"
        else:
            congestion = "Critical"
        
        # Generate hotspots
        hotspots = []
        for _ in range(max(1, int(zone["current_users"] / 100))):
            hotspots.append({
                "x": random.uniform(20, 80),
                "y": random.uniform(20, 80),
                "intensity": random.uniform(0.3, 1.0) * density
            })
        
        zones_data[zone_id] = {
            "zone_id": zone_id,
            "name": zone["name"],
            "capacity": zone["capacity"],
            "current_users": zone["current_users"],
            "density": round(density, 2),
            "congestion_level": congestion,
            "mood_score": round(mood, 1),
            "hotspots": hotspots,
            "gates": zone.get("gates", []),
            "facilities": zone.get("facilities", {})
        }
    
    # Generate alerts
    alerts = []
    for zone_id, data in zones_data.items():
        if data["density"] > 0.85:
            alerts.append({
                "severity": "critical",
                "zone": zone_id,
                "message": f"{data['name']}: Critical capacity ({int(data['density']*100)}%)"
            })
        elif data["density"] > 0.75:
            alerts.append({
                "severity": "high",
                "zone": zone_id,
                "message": f"{data['name']}: High congestion. Consider alternative routes."
            })
    
    return {
        "timestamp": datetime.now().isoformat(),
        "total_users": total_users,
        "total_capacity": total_capacity,
        "overall_density": round(overall_density, 2),
        "overall_mood": round(overall_mood, 1),
        "zones": zones_data,
        "alerts": alerts,
        "predicted_bottlenecks": [
            {"zone": "main_food_court", "eta_minutes": random.randint(5, 15), "severity": "medium"}
        ] if overall_density > 0.5 else []
    }

# ============ FEATURE 2: SMART ASSISTANT ============

@router.post("/smart-assistant", response_model=SmartAssistantOutput)
async def smart_assistant(data: SmartAssistantInput):
    """Get 'Leave Now / Wait / Reroute' recommendation"""
    user_profile = user_profiles.get(data.user_id)
    accessibility = user_profile.accessibility_needs if user_profile else AccessibilityLevel.NONE
    
    recommendation = ai_service.get_smart_assistant_recommendation(
        user_id=data.user_id,
        current_location=data.current_location,
        destination=data.destination,
        time_constraint=data.time_constraint,
        user_section=user_profile.linked_ticket.get("section") if user_profile and user_profile.linked_ticket else None,
        accessibility=accessibility
    )
    return recommendation

# ============ FEATURE 3: DYNAMIC QUEUE HOPPING ============

@router.post("/queue-hopping", response_model=QueueHoppingOutput)
async def queue_hopping(data: QueueHoppingInput):
    """Get best restroom or food option based on distance, wait, crowd"""
    user_profile = user_profiles.get(data.user_id)
    section = user_profile.linked_ticket.get("section") if user_profile and user_profile.linked_ticket else None
    
    return ai_service.get_queue_hopping_recommendation(
        user_id=data.user_id,
        facility_type=data.facility_type,
        current_location=data.current_location,
        user_section=section
    )

# ============ FEATURE 4: SEAT-AWARE EXPERIENCE ============

@router.post("/link-ticket")
async def link_ticket(ticket: TicketLink):
    """Link user's ticket for personalized experience"""
    if ticket.user_id not in user_profiles:
        user_profiles[ticket.user_id] = UserProfile(
            user_id=ticket.user_id,
            name=f"User_{ticket.user_id}"
        )
    
    user_profiles[ticket.user_id].linked_ticket = {
        "section": ticket.section,
        "row": ticket.row,
        "seat": ticket.seat,
        "gate": ticket.gate,
        "event_id": ticket.event_id
    }
    
    # Get personalized info
    seat_info = ai_service.get_seat_aware_info(ticket.section, ticket.row, ticket.seat)
    
    return {
        "status": "success",
        "message": f"Ticket linked! Your seat: Section {ticket.section}, Row {ticket.row}, Seat {ticket.seat}",
        "personalized_info": seat_info
    }

@router.get("/seat-info/{user_id}")
async def get_seat_info(user_id: str):
    """Get seat-aware personalized information"""
    user = user_profiles.get(user_id)
    if not user or not user.linked_ticket:
        raise HTTPException(status_code=404, detail="No ticket linked")
    
    ticket = user.linked_ticket
    return ai_service.get_seat_aware_info(ticket["section"], ticket["row"], ticket["seat"])

# ============ FEATURE 5: FAMILY/GROUP SYNC ============

@router.post("/group/create")
async def create_group(group: GroupCreate):
    """Create a family/group sync group"""
    result = ai_service.create_group(group.group_id, group.creator_id, group.name, group.members)
    return {"status": "success", "group": result}

@router.get("/group/{group_id}")
async def get_group_sync(group_id: str):
    """Get group sync status"""
    # In real app, would get actual member locations
    member_locations = {}
    return ai_service.get_group_sync(group_id, member_locations)

@router.post("/group/meet-here")
async def meet_me_here(data: MeetMeHere):
    """Create 'Meet Me Here' safe zone"""
    result = ai_service.create_meet_me_here(data.group_id, data.creator_id, 
                                             data.meeting_point["x"], data.meeting_point["y"])
    return {"status": "success", "meeting_point": result}

# ============ FEATURE 6: ACCESSIBILITY MODE ============

@router.get("/accessible-route/{user_id}")
async def get_accessible_route(user_id: str, current_x: float, current_y: float, 
                               dest_x: float, dest_y: float):
    """Get step-free, elevator-available route"""
    user = user_profiles.get(user_id)
    accessibility = user.accessibility_needs if user else AccessibilityLevel.NONE
    
    return ai_service.get_accessible_route(
        current_location=[current_x, current_y],
        destination=[dest_x, dest_y],
        accessibility_level=accessibility
    )

# ============ FEATURE 7: STAFF HEATMAP & INCIDENTS ============

@router.get("/staff/heatmap")
async def get_staff_heatmap():
    """Get crowd heatmap data for staff dashboard"""
    return ai_service.get_staff_heatmap_data()

@router.get("/staff/alerts")
async def get_staff_alerts():
    """Get all active alerts for staff"""
    heatmap = ai_service.get_staff_heatmap_data()
    return {
        "timestamp": datetime.now().isoformat(),
        "critical_zones": heatmap["critical_zones"],
        "queue_buildups": heatmap["queue_buildups"],
        "restroom_overload": heatmap["restroom_overload"],
        "blocked_corridors": heatmap["blocked_corridors"],
        "emergency_surge_detected": any(z["density"] > 0.9 for z in heatmap["zones"])
    }

# ============ FEATURE 8: SMART BROADCASTS ============

@router.post("/broadcast", response_model=BroadcastResponse)
async def create_broadcast(broadcast: BroadcastCreate):
    """Create targeted zone broadcast"""
    result = ai_service.create_broadcast(
        sender_id=broadcast.sender_id,
        target_zones=broadcast.target_zones,
        message=broadcast.message,
        priority=broadcast.priority,
        broadcast_type=broadcast.broadcast_type
    )
    return BroadcastResponse(
        broadcast_id=result["broadcast_id"],
        sent_at=result["sent_at"],
        recipients_count=result["recipients_count"],
        target_zones=result["target_zones"]
    )

@router.get("/broadcasts/active")
async def get_active_broadcasts():
    """Get active broadcasts for user's zone"""
    # In real app, would filter by user's zone
    return {
        "broadcasts": [
            {
                "message": "Gate C is crowded, use Gate D",
                "priority": "high",
                "zone": "east_stands",
                "sent_at": datetime.now().isoformat()
            }
        ]
    }

# ============ FEATURE 9: DIGITAL TWIN DATA ============

@router.get("/digital-twin")
async def get_digital_twin_data():
    """Get live data for digital twin visualization"""
    return {
        "timestamp": datetime.now().isoformat(),
        "zones": ai_service.stadium_zones,
        "facilities": ai_service.facilities,
        "agents": [
            {"x": random.uniform(10, 90), "y": random.uniform(10, 90), "zone": random.choice(list(ai_service.stadium_zones.keys()))}
            for _ in range(200)
        ]
    }

# ============ FEATURE 10: POST-EVENT EXIT PLANNER ============

@router.post("/exit-strategy", response_model=ExitStrategyOutput)
async def get_exit_strategy(data: ExitStrategyInput):
    """Get optimal post-event exit strategy"""
    user = user_profiles.get(data.user_id)
    section = user.linked_ticket.get("section") if user and user.linked_ticket else "201"
    
    # Use AI service for exit strategy
    prediction = ai_service.predict_congestion("21:00", 50000)
    return ai_service.recommend_exit_strategy(
        current_location=tuple(data.current_location),
        zone_id=data.zone_id,
        crowd_density=prediction.congestion_score / 100,
        event_end_time=data.event_end_time
    )

@router.post("/post-event-exit")
async def plan_post_event_exit(user_id: str, section: str):
    """Plan optimal post-event exit"""
    return ai_service.plan_post_event_exit(user_id, section)

# ============ CREATIVE FEATURE: FOOD ORDERING ============

@router.get("/food-predictions")
async def get_food_predictions(user_id: str = None, stall_id: str = None):
    """Get food timing predictions"""
    user_loc = [50, 50]  # Default location
    if user_id in user_states:
        user_loc = [user_states[user_id].x, user_states[user_id].y]
    
    return {
        "predictions": ai_service.predict_food_timing(user_loc, stall_id)
    }

# ============ CREATIVE FEATURE: LOST PERSON ASSISTANCE ============

@router.post("/sos-beacon", response_model=SOSResponse)
async def activate_sos(data: SOSBeacon):
    """Activate SOS beacon for lost person assistance"""
    return ai_service.activate_sos_beacon(
        user_id=data.user_id,
        location=data.location,
        beacon_type=data.beacon_type
    )

@router.post("/lost-person")
async def report_lost_person(alert: LostPersonAlert):
    """Report lost person alert"""
    return {
        "status": "dispatched",
        "alert_id": f"LOST-{random.randint(1000, 9999)}",
        "message": f"Searching for {alert.lost_person_name}. Notifying nearby staff.",
        "nearby_staff_notified": random.randint(3, 8)
    }

# ============ USER PROFILE ENDPOINTS ============

@router.post("/user/profile")
async def create_or_update_profile(profile: UserProfile):
    """Create or update user profile"""
    user_profiles[profile.user_id] = profile
    return {"status": "success", "profile": profile}

@router.get("/user/{user_id}")
async def get_user_profile(user_id: str):
    """Get user profile"""
    if user_id not in user_profiles:
        raise HTTPException(status_code=404, detail="User not found")
    return user_profiles[user_id]

# ============ ZONE SIMULATION ENDPOINTS ============

@router.post("/simulate/update-zone")
async def simulate_update_zone(zone_id: str, user_count: int):
    """Update zone user count (for simulation)"""
    ai_service.update_zone_users(zone_id, user_count)
    return {"status": "success", "zone_id": zone_id, "current_users": user_count}

@router.post("/simulate/update-queue")
async def simulate_update_queue(facility_id: str, queue_length: int):
    """Update facility queue (for simulation)"""
    ai_service.update_facility_queue(facility_id, queue_length)
    return {"status": "success", "facility_id": facility_id, "queue_length": queue_length}
