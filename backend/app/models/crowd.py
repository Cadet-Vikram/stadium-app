from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

# Enums for type safety
class CongestionLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class EmergencyType(str, Enum):
    MEDICAL = "Medical"
    FIRE = "Fire"
    CROWD = "Crowd"
    LOST_CHILD = "Lost Child"
    SECURITY = "Security"

class RecommendationType(str, Enum):
    LEAVE_NOW = "leave_now"
    WAIT = "wait"
    REROUTE = "reroute"

class AccessibilityLevel(str, Enum):
    NONE = "none"
    WHEELCHAIR = "wheelchair"
    ELDERLY = "elderly"
    LIMITED_MOBILITY = "limited_mobility"

# ============ USER & LOCATION MODELS ============

class UserLocation(BaseModel):
    user_id: str
    x: float
    y: float
    zone_id: str
    timestamp: str
    section: Optional[str] = None
    row: Optional[str] = None
    seat: Optional[str] = None

class UserProfile(BaseModel):
    user_id: str
    name: str
    email: Optional[str] = None
    role: str = "fan"
    accessibility_needs: AccessibilityLevel = AccessibilityLevel.NONE
    reward_points: int = 0
    linked_ticket: Optional[dict] = None

class TicketLink(BaseModel):
    user_id: str
    section: str
    row: str
    seat: str
    gate: str
    event_id: str

# ============ CROWD & ZONE MODELS ============

class CrowdDensity(BaseModel):
    location_id: str
    density_score: float
    user_count: int
    congestion_level: CongestionLevel
    mood_score: Optional[float] = None

class ZoneInfo(BaseModel):
    zone_id: str
    name: str
    capacity: int
    current_users: int
    density: float
    congestion_level: CongestionLevel
    mood_score: float
    hotspots: List[dict] = []
    facilities: Optional[dict] = None

class CrowdPulse(BaseModel):
    timestamp: str
    total_users: int
    total_capacity: int
    overall_density: float
    overall_mood: float
    zones: Dict[str, ZoneInfo]
    alerts: List[dict] = []

# ============ PREDICTION MODELS ============

class PredictionInput(BaseModel):
    time_of_day: str
    current_users: int
    location_coords: List[float] = [50, 50]
    zone_id: Optional[str] = None

class PredictionOutput(BaseModel):
    predicted_congestion: str
    congestion_score: float
    confidence_score: float
    recommended_action: str
    flow_rate: float
    predicted_bottlenecks: List[dict] = []
    recommendation_type: RecommendationType
    wait_time_minutes: Optional[int] = None

class ExitStrategyInput(BaseModel):
    user_id: str
    current_location: List[float]
    zone_id: str
    event_end_time: Optional[str] = None

class ExitStrategyOutput(BaseModel):
    recommended_exit: str
    route_type: str
    eta_minutes: int
    alternative_exits: List[dict] = []
    stagger_time: Optional[str] = None

# ============ SMART ASSISTANT MODELS ============

class SmartAssistantInput(BaseModel):
    user_id: str
    current_location: List[float]
    destination: Optional[str] = None
    time_constraint: Optional[str] = None

class SmartAssistantOutput(BaseModel):
    recommendation_type: RecommendationType
    message: str
    action: str
    wait_time_minutes: Optional[int] = None
    route: Optional[dict] = None
    alternative_options: List[dict] = []
    reward_points: Optional[int] = None

# ============ QUEUE & FACILITY MODELS ============

class FacilityQueue(BaseModel):
    facility_id: str
    facility_type: str
    name: str
    current_wait_minutes: int
    distance_from_user: float
    current_queue_length: int
    estimated_service_time: int
    recommendation_score: float

class QueueHoppingInput(BaseModel):
    user_id: str
    facility_type: str
    current_location: List[float]
    user_section: Optional[str] = None

class QueueHoppingOutput(BaseModel):
    recommended_facility: FacilityQueue
    alternatives: List[FacilityQueue]
    savings_minutes: int

# ============ GROUP SYNC MODELS ============

class GroupMember(BaseModel):
    user_id: str
    name: str
    location: Optional[dict] = None
    status: str = "active"

class GroupCreate(BaseModel):
    group_id: str
    creator_id: str
    name: str
    members: List[str]

class GroupSync(BaseModel):
    group_id: str
    meeting_point: Optional[dict] = None
    members: List[GroupMember]
    status: str
    eta_to_meeting: Optional[int] = None

class MeetMeHere(BaseModel):
    group_id: str
    creator_id: str
    meeting_point: dict
    safe_zone: bool = True
    expires_at: str

# ============ EMERGENCY & BROADCAST MODELS ============

class EmergencyRequest(BaseModel):
    user_id: str
    location: List[float]
    zone_id: str
    type: EmergencyType
    description: Optional[str] = None
    severity: str = "medium"

class EmergencyResponse(BaseModel):
    tracking_id: str
    status: str
    eta: str
    responders: List[str] = []
    instructions: str

class BroadcastCreate(BaseModel):
    sender_id: str
    target_zones: List[str]
    message: str
    priority: str = "normal"
    broadcast_type: str = "general"

class BroadcastResponse(BaseModel):
    broadcast_id: str
    sent_at: str
    recipients_count: int
    target_zones: List[str]

# ============ FOOD ORDERING MODELS ============

class FoodPreOrder(BaseModel):
    user_id: str
    stall_id: str
    items: List[dict]
    estimated_arrival: str
    current_queue_time: int

class FoodPrediction(BaseModel):
    stall_id: str
    stall_name: str
    current_wait: int
    predicted_wait_at_arrival: int
    recommendation: str
    savings_if_order_now: int

# ============ LOST PERSON MODELS ============

class LostPersonAlert(BaseModel):
    reporter_id: str
    lost_person_id: str
    lost_person_name: str
    last_seen_location: dict
    description: str
    photo_url: Optional[str] = None

class SOSBeacon(BaseModel):
    user_id: str
    location: List[float]
    beacon_type: str
    timestamp: str

class SOSResponse(BaseModel):
    beacon_id: str
    status: str
    nearest_staff: List[dict] = []
    instructions: str

# ============ REWARD MODELS ============

class RewardPoints(BaseModel):
    user_id: str
    points: int
    reason: str

class RewardStatus(BaseModel):
    user_id: str
    total_points: int
    tier: str
    recent_rewards: List[dict] = []
    available_rewards: List[dict] = []

# ============ VOICE AI ============

class VoiceRequest(BaseModel):
    user_id: str
    query: str
    context: Optional[dict] = None

class VoiceResponse(BaseModel):
    response: str
    action_items: Optional[List[dict]] = None
