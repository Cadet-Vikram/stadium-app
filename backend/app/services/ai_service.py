import os
from groq import Groq
from dotenv import load_dotenv
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from datetime import datetime, timedelta
import pickle
import random
from typing import Dict, List, Optional
from app.models.crowd import (
    RecommendationType, AccessibilityLevel, ZoneInfo, 
    SmartAssistantOutput, QueueHoppingOutput, FacilityQueue,
    ExitStrategyOutput, VoiceResponse, GroupSync, MeetMeHere, SOSResponse,
    FoodPrediction, PredictionOutput
)

load_dotenv()

class AIService:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.client = Groq(api_key=self.api_key) if self.api_key else None
        self.congestion_model = LinearRegression()
        self.flow_model = RandomForestRegressor(n_estimators=10, random_state=42)
        self._train_models()
        
        # Stadium data
        self.stadium_zones = self._init_stadium_zones()
        self.facilities = self._init_facilities()
        self.groups = {}
        self.sos_beacons = {}

    def _init_stadium_zones(self) -> Dict[str, dict]:
        """Initialize stadium zones with realistic data"""
        return {
            "north_concourse": {
                "name": "North Concourse",
                "capacity": 500,
                "current_users": 0,
                "gates": ["Gate A", "Gate B"],
                "facilities": {"restrooms": 4, "food": 2, "first_aid": 1},
                "accessibility": {"elevators": 2, "ramps": 1}
            },
            "south_concourse": {
                "name": "South Concourse", 
                "capacity": 500,
                "current_users": 0,
                "gates": ["Gate C", "Gate D"],
                "facilities": {"restrooms": 4, "food": 2, "first_aid": 1},
                "accessibility": {"elevators": 2, "ramps": 1}
            },
            "east_stands": {
                "name": "East Stands",
                "capacity": 2000,
                "current_users": 0,
                "sections": ["201-210"],
                "facilities": {"restrooms": 8, "food": 4, "first_aid": 2},
                "accessibility": {"elevators": 4, "ramps": 2}
            },
            "west_stands": {
                "name": "West Stands",
                "capacity": 2000,
                "current_users": 0,
                "sections": ["211-220"],
                "facilities": {"restrooms": 8, "food": 4, "first_aid": 2},
                "accessibility": {"elevators": 4, "ramps": 2}
            },
            "main_food_court": {
                "name": "Main Food Court",
                "capacity": 300,
                "current_users": 0,
                "stalls": 12,
                "facilities": {"restrooms": 2, "food": 12, "first_aid": 1},
                "accessibility": {"elevators": 1, "ramps": 1}
            },
            "merch_plaza": {
                "name": "Merchandise Plaza",
                "capacity": 200,
                "current_users": 0,
                "shops": 8,
                "facilities": {"restrooms": 2, "first_aid": 1},
                "accessibility": {"elevators": 1, "ramps": 1}
            },
            "vip_lounge": {
                "name": "VIP Lounge",
                "capacity": 150,
                "current_users": 0,
                "facilities": {"restrooms": 2, "food": 1, "first_aid": 1},
                "accessibility": {"elevators": 1, "ramps": 0}
            }
        }

    def _init_facilities(self) -> Dict[str, List[dict]]:
        """Initialize facilities (restrooms, food stalls, etc.)"""
        return {
            "restrooms": [
                {"id": "restroom_1", "name": "North Concourse Restroom", "zone": "north_concourse", "x": 20, "y": 30, "capacity": 20, "current_queue": 0},
                {"id": "restroom_2", "name": "South Concourse Restroom", "zone": "south_concourse", "x": 80, "y": 70, "capacity": 20, "current_queue": 0},
                {"id": "restroom_3", "name": "East Stand Restroom A", "zone": "east_stands", "x": 70, "y": 40, "capacity": 25, "current_queue": 0},
                {"id": "restroom_4", "name": "East Stand Restroom B", "zone": "east_stands", "x": 75, "y": 50, "capacity": 25, "current_queue": 0},
                {"id": "restroom_5", "name": "West Stand Restroom A", "zone": "west_stands", "x": 25, "y": 40, "capacity": 25, "current_queue": 0},
                {"id": "restroom_6", "name": "West Stand Restroom B", "zone": "west_stands", "x": 30, "y": 50, "capacity": 25, "current_queue": 0},
                {"id": "restroom_7", "name": "Food Court Restroom", "zone": "main_food_court", "x": 50, "y": 50, "capacity": 15, "current_queue": 0},
                {"id": "restroom_8", "name": "Merch Plaza Restroom", "zone": "merch_plaza", "x": 60, "y": 80, "capacity": 15, "current_queue": 0},
            ],
            "food": [
                {"id": "food_1", "name": "Burger King", "zone": "main_food_court", "x": 45, "y": 45, "capacity": 50, "current_queue": 0, "avg_service_time": 5},
                {"id": "food_2", "name": "Pizza Hut", "zone": "main_food_court", "x": 50, "y": 48, "capacity": 40, "current_queue": 0, "avg_service_time": 7},
                {"id": "food_3", "name": "Hot Dog Stand", "zone": "main_food_court", "x": 48, "y": 52, "capacity": 30, "current_queue": 0, "avg_service_time": 3},
                {"id": "food_4", "name": "Asian Cuisine", "zone": "main_food_court", "x": 52, "y": 50, "capacity": 35, "current_queue": 0, "avg_service_time": 6},
                {"id": "food_5", "name": "Coffee & Snacks", "zone": "north_concourse", "x": 22, "y": 32, "capacity": 20, "current_queue": 0, "avg_service_time": 2},
                {"id": "food_6", "name": "Beer Garden", "zone": "merch_plaza", "x": 58, "y": 78, "capacity": 60, "current_queue": 0, "avg_service_time": 4},
            ]
        }

    def _train_models(self):
        """Train ML models on synthetic data"""
        np.random.seed(42)
        hours = np.random.randint(0, 24, 200).reshape(-1, 1)
        users = np.random.randint(0, 50000, 200).reshape(-1, 1)
        dow = np.random.randint(0, 7, 200).reshape(-1, 1)
        event = np.random.randint(0, 2, 200).reshape(-1, 1)
        X = np.hstack((hours, users, dow, event))

        y_congestion = (X[:, 0] * 2 + X[:, 1] / 500 + X[:, 2] * 3 + X[:, 3] * 20) + np.random.normal(0, 5, 200)
        self.congestion_model.fit(X, y_congestion)

        y_flow = (100 + X[:, 0] * 5 + X[:, 1] / 1000) + np.random.normal(0, 10, 200)
        self.flow_model.fit(X, y_flow)

    def _calculate_mood_score(self, density: float, wait_time: int) -> float:
        """Calculate crowd mood score (0-100) based on density and wait time"""
        # Lower density = better mood, higher wait = worse mood
        density_factor = (1 - density) * 50  # 0-50 points
        wait_factor = max(0, 50 - wait_time * 2)  # 0-50 points
        return round(density_factor + wait_factor, 1)

    def _get_zone_for_location(self, x: float, y: float) -> str:
        """Map x,y coordinates to zone_id"""
        if x < 35:
            return "west_stands" if y < 60 else "north_concourse"
        elif x > 65:
            return "east_stands" if y < 60 else "south_concourse"
        elif 40 < x < 60 and 40 < y < 60:
            return "main_food_court"
        else:
            return "merch_plaza"

    # ============ CORE PREDICTION METHODS ============

    def predict_congestion(self, time_str: str, user_count: int, day_of_week: int = 0, 
                          is_event_day: bool = False, zone_id: str = None) -> PredictionOutput:
        """Predict congestion with full output"""
        try:
            hour = int(time_str.split(':')[0])
        except:
            hour = 12

        X_pred = np.array([[hour, user_count, day_of_week, int(is_event_day)]])
        congestion_score = self.congestion_model.predict(X_pred)[0]
        flow_rate = self.flow_model.predict(X_pred)[0]

        congestion_score = max(0, min(100, congestion_score))

        if congestion_score < 30:
            level, action, rec_type = "Low", "Great timing! Minimal crowds. Enjoy freely.", RecommendationType.LEAVE_NOW
            confidence = 0.92
            wait_time = 0
        elif congestion_score < 60:
            level, action, rec_type = "Medium", "Moderate activity. Consider alternate routes via west corridor.", RecommendationType.WAIT
            confidence = 0.88
            wait_time = random.randint(2, 5)
        elif congestion_score < 85:
            level, action, rec_type = "High", "Heavy congestion detected. AI rerouting recommended.", RecommendationType.REROUTE
            confidence = 0.85
            wait_time = random.randint(5, 10)
        else:
            level, action, rec_type = "Critical", "Extreme congestion! Emergency egress routes available. Follow staff guidance.", RecommendationType.REROUTE
            confidence = 0.80
            wait_time = random.randint(10, 15)

        # Predict bottlenecks
        bottlenecks = []
        if congestion_score > 60:
            for zone, data in self.stadium_zones.items():
                if data["current_users"] / data["capacity"] > 0.7:
                    bottlenecks.append({
                        "zone": zone,
                        "eta_minutes": random.randint(5, 15),
                        "severity": "high" if congestion_score > 80 else "medium"
                    })

        return PredictionOutput(
            predicted_congestion=level,
            congestion_score=float(congestion_score),
            confidence_score=confidence,
            recommended_action=action,
            flow_rate=float(flow_rate),
            predicted_bottlenecks=bottlenecks,
            recommendation_type=rec_type,
            wait_time_minutes=wait_time
        )

    def recommend_exit_strategy(self, current_location: tuple, zone_id: str, 
                                crowd_density: float, event_end_time: str = None) -> ExitStrategyOutput:
        """Recommend optimal exit strategy"""
        exits = {
            "north_exit": {"name": "North Gate Exit", "x": 50, "y": 10, "capacity": 2000},
            "south_exit": {"name": "South Gate Exit", "x": 50, "y": 90, "capacity": 2000},
            "east_exit": {"name": "East Gate Exit", "x": 90, "y": 50, "capacity": 1500},
            "west_exit": {"name": "West Gate Exit", "x": 10, "y": 50, "capacity": 1500}
        }

        # Find closest exit
        closest = min(exits.items(), key=lambda e: abs(e[1]["x"] - current_location[0]) + abs(e[1]["y"] - current_location[1]))
        
        if crowd_density < 0.3:
            route_type = "direct"
            eta = 5
            stagger_time = None
        elif crowd_density < 0.6:
            route_type = "staggered"
            eta = 8
            stagger_time = "15-20 mins after final whistle"
        else:
            route_type = "emergency"
            eta = 3
            stagger_time = "Immediate evacuation"

        alternatives = [
            {"exit": e["name"], "eta": eta + random.randint(2, 5)} 
            for k, e in exits.items() if k != closest[0]
        ]

        return ExitStrategyOutput(
            recommended_exit=closest[1]["name"],
            route_type=route_type,
            eta_minutes=eta,
            alternative_exits=alternatives,
            stagger_time=stagger_time
        )

    # ============ SMART ASSISTANT - FEATURE 2 ============

    def get_smart_assistant_recommendation(self, user_id: str, current_location: List[float],
                                           destination: str = None, time_constraint: str = None,
                                           user_section: str = None, accessibility: AccessibilityLevel = AccessibilityLevel.NONE) -> SmartAssistantOutput:
        """Generate smart 'Leave Now / Wait / Reroute' recommendation"""
        
        zone_id = self._get_zone_for_location(current_location[0], current_location[1])
        zone_data = self.stadium_zones.get(zone_id, {"capacity": 1000, "current_users": 500})
        density = zone_data["current_users"] / zone_data["capacity"] if zone_data["capacity"] > 0 else 0.5
        
        current_time = datetime.now()
        hour = current_time.hour
        
        # Determine recommendation based on multiple factors
        if time_constraint == "before_kickoff" and hour >= 18:
            # Game starting soon - urgent
            if density < 0.5:
                return SmartAssistantOutput(
                    recommendation_type=RecommendationType.LEAVE_NOW,
                    message=f"Leave now to reach your seat before kickoff! Gate is {random.randint(3, 8)} mins away.",
                    action="leave_now",
                    route={"direction": "direct", "eta_minutes": random.randint(3, 8)},
                    reward_points=50
                )
            else:
                return SmartAssistantOutput(
                    recommendation_type=RecommendationType.REROUTE,
                    message=f"Reroute through Corridor 2 to avoid the rush at your gate. Saves {random.randint(5, 12)} mins.",
                    action="reroute_via_corridor_2",
                    route={"direction": "alternate", "eta_minutes": random.randint(5, 10)},
                    alternative_options=[
                        {"option": "Wait 4 minutes", "reason": "Gate A queue will clear"},
                        {"option": "Use Gate B instead", "reason": "Currently 60% less crowded"}
                    ],
                    reward_points=75
                )
        
        elif density > 0.7:
            # High congestion - recommend wait or reroute
            wait_time = random.randint(3, 8)
            return SmartAssistantOutput(
                recommendation_type=RecommendationType.WAIT,
                message=f"Wait {wait_time} minutes, then go to {random.choice(['Gate B', 'Gate C', 'North Concourse'])}.",
                action=f"wait_{wait_time}_minutes",
                wait_time_minutes=wait_time,
                alternative_options=[
                    {"option": "Reroute now", "reason": "Via alternative corridor"},
                    {"option": "Use different gate", "reason": "30% less crowded"}
                ],
                reward_points=25
            )
        
        elif accessibility != AccessibilityLevel.NONE:
            # Accessibility mode - prefer step-free routes
            return SmartAssistantOutput(
                recommendation_type=RecommendationType.LEAVE_NOW,
                message="Use elevator-accessible route via West Wing. Elevators operational.",
                action="leave_via_accessible_route",
                route={"direction": "accessible", "eta_minutes": random.randint(5, 10), "has_elevator": True},
                reward_points=50
            )
        
        else:
            # Normal conditions
            return SmartAssistantOutput(
                recommendation_type=RecommendationType.LEAVE_NOW,
                message="Optimal conditions. Proceed directly to your destination.",
                action="leave_now",
                route={"direction": "direct", "eta_minutes": random.randint(2, 5)},
                reward_points=25
            )

    # ============ DYNAMIC QUEUE HOPPING - FEATURE 3 ============

    def get_queue_hopping_recommendation(self, user_id: str, facility_type: str,
                                         current_location: List[float],
                                         user_section: str = None) -> QueueHoppingOutput:
        """Suggest best restroom or food option based on distance, wait, and crowd"""
        
        facilities = self.facilities.get(facility_type, [])
        if not facilities:
            return QueueHoppingOutput(
                recommended_facility=FacilityQueue(
                    facility_id="none", facility_type=facility_type, name="No facilities found",
                    current_wait_minutes=0, distance_from_user=0, current_queue_length=0,
                    estimated_service_time=0, recommendation_score=0
                ),
                alternatives=[],
                savings_minutes=0
            )

        scored_facilities = []
        for f in facilities:
            # Calculate distance
            distance = abs(f["x"] - current_location[0]) + abs(f["y"] - current_location[1])
            
            # Simulate current queue (in real app, this would be real-time data)
            current_queue = f.get("current_queue", 0)
            wait_time = current_queue * 2  # 2 mins per person in queue
            service_time = f.get("avg_service_time", 3)
            total_wait = wait_time + service_time
            
            # Calculate recommendation score (lower is better)
            # Weight: 40% distance, 40% wait time, 20% section proximity
            section_bonus = 0
            if user_section:
                if (user_section.startswith("2") and f["zone"] in ["east_stands", "west_stands"]) or \
                   (user_section.startswith("1") and f["zone"] in ["north_concourse", "south_concourse"]):
                    section_bonus = 10
            
            score = (distance * 0.4) + (total_wait * 0.4) - section_bonus
            
            scored_facilities.append({
                "facility": f,
                "distance": distance,
                "wait_time": total_wait,
                "score": score,
                "queue_length": current_queue
            })

        # Sort by score (lower is better)
        scored_facilities.sort(key=lambda x: x["score"])
        
        best = scored_facilities[0]
        alternatives = scored_facilities[1:3]  # Top 2 alternatives
        
        # Calculate savings
        worst_wait = max(f["wait_time"] for f in scored_facilities)
        savings = worst_wait - best["wait_time"]

        return QueueHoppingOutput(
            recommended_facility=FacilityQueue(
                facility_id=best["facility"]["id"],
                facility_type=facility_type,
                name=best["facility"]["name"],
                current_wait_minutes=best["wait_time"],
                distance_from_user=best["distance"],
                current_queue_length=best["queue_length"],
                estimated_service_time=best["facility"].get("avg_service_time", 3),
                recommendation_score=100 - best["score"]  # Convert to higher = better
            ),
            alternatives=[
                FacilityQueue(
                    facility_id=a["facility"]["id"],
                    facility_type=facility_type,
                    name=a["facility"]["name"],
                    current_wait_minutes=a["wait_time"],
                    distance_from_user=a["distance"],
                    current_queue_length=a["queue_length"],
                    estimated_service_time=a["facility"].get("avg_service_time", 3),
                    recommendation_score=100 - a["score"]
                )
                for a in alternatives
            ],
            savings_minutes=savings
        )

    # ============ SEAT-AWARE EXPERIENCE - FEATURE 4 ============

    def get_seat_aware_info(self, section: str, row: str, seat: str) -> dict:
        """Get personalized info based on user's ticket"""
        
        # Map section to nearest facilities
        section_info = {
            "201-210": {"nearest_gate": "Gate C", "nearest_restroom": "East Stand Restroom A", 
                       "nearest_food": "Asian Cuisine", "best_exit": "East Gate Exit"},
            "211-220": {"nearest_gate": "Gate D", "nearest_restroom": "West Stand Restroom A",
                       "nearest_food": "Coffee & Snacks", "best_exit": "West Gate Exit"},
            "101-110": {"nearest_gate": "Gate A", "nearest_restroom": "North Concourse Restroom",
                       "nearest_food": "Burger King", "best_exit": "North Gate Exit"},
            "111-120": {"nearest_gate": "Gate B", "nearest_restroom": "South Concourse Restroom",
                       "nearest_food": "Beer Garden", "best_exit": "South Gate Exit"}
        }
        
        section_prefix = section[:3] if section else "201"
        info = section_info.get(section_prefix, section_info["201-210"])
        
        return {
            "section": section,
            "row": row,
            "seat": seat,
            **info,
            "accessibility_nearby": {
                "elevators": True,
                "ramps": section_prefix in ["201-220"],
                "accessible_restroom": True
            }
        }

    # ============ GROUP SYNC - FEATURE 5 ============

    def create_group(self, group_id: str, creator_id: str, name: str, member_ids: List[str]) -> dict:
        """Create a family/group sync group"""
        self.groups[group_id] = {
            "group_id": group_id,
            "creator_id": creator_id,
            "name": name,
            "members": [{"user_id": m, "status": "active"} for m in member_ids],
            "meeting_point": None,
            "created_at": datetime.now().isoformat()
        }
        return self.groups[group_id]

    def get_group_sync(self, group_id: str, member_locations: Dict[str, dict]) -> GroupSync:
        """Get group sync status with meeting recommendations"""
        group = self.groups.get(group_id)
        if not group:
            return GroupSync(group_id=group_id, members=[], status="not_found", eta_to_meeting=None)
        
        # Calculate meeting point based on member locations
        if member_locations:
            avg_x = sum(m["x"] for m in member_locations.values()) / len(member_locations)
            avg_y = sum(m["y"] for m in member_locations.values()) / len(member_locations)
            
            meeting_point = {
                "x": avg_x,
                "y": avg_y,
                "zone_id": self._get_zone_for_location(avg_x, avg_y),
                "name": "Central Meeting Point"
            }
            
            # Calculate ETA for each member
            etas = []
            for mid, loc in member_locations.items():
                distance = abs(loc["x"] - avg_x) + abs(loc["y"] - avg_y)
                eta = int(distance / 10)  # Assume 10 units per minute walking speed
                etas.append(eta)
            
            avg_eta = sum(etas) / len(etas) if etas else 0
            status = "traveling" if avg_eta > 2 else "meeting"
        else:
            meeting_point = None
            avg_eta = None
            status = "separated"

        return GroupSync(
            group_id=group_id,
            meeting_point=meeting_point,
            members=[{"user_id": m["user_id"], "name": m.get("name", m["user_id"]), 
                     "location": member_locations.get(m["user_id"]), "status": "active"}
                    for m in group["members"]],
            status=status,
            eta_to_meeting=int(avg_eta) if avg_eta else None
        )

    def create_meet_me_here(self, group_id: str, creator_id: str, x: float, y: float) -> MeetMeHere:
        """Create a 'Meet Me Here' safe zone marker"""
        zone_id = self._get_zone_for_location(x, y)
        expires = (datetime.now() + timedelta(minutes=30)).isoformat()
        
        return MeetMeHere(
            group_id=group_id,
            creator_id=creator_id,
            meeting_point={"x": x, "y": y, "zone_id": zone_id, "name": "Safe Zone Meeting Point"},
            safe_zone=True,
            expires_at=expires
        )

    # ============ ACCESSIBILITY MODE - FEATURE 6 ============

    def get_accessible_route(self, current_location: List[float], destination: List[float],
                            accessibility_level: AccessibilityLevel) -> dict:
        """Get step-free, elevator-available route for accessibility needs"""
        
        if accessibility_level == AccessibilityLevel.NONE:
            return {"route": "direct", "accessible": False}
        
        # Find accessible path
        accessible_zones = ["north_concourse", "south_concourse", "east_stands", "west_stands"]
        
        return {
            "route": "accessible",
            "accessible": True,
            "has_elevator": True,
            "has_ramp": accessibility_level in [AccessibilityLevel.ELDERLY, AccessibilityLevel.LIMITED_MOBILITY],
            "estimated_time": random.randint(8, 15),
            "avoid_stairs": True,
            "elevator_locations": [
                {"zone": "north_concourse", "floor": "1-3"},
                {"zone": "east_stands", "floor": "1-5"},
                {"zone": "west_stands", "floor": "1-5"}
            ],
            "recommendation": "Use elevators in East or West stands for step-free access to all levels."
        }

    # ============ STAFF HEATMAP & INCIDENTS - FEATURE 7 ============

    def get_staff_heatmap_data(self) -> dict:
        """Get crowd heatmap data for staff dashboard"""
        heatmap_data = []
        
        for zone_id, zone in self.stadium_zones.items():
            density = zone["current_users"] / zone["capacity"] if zone["capacity"] > 0 else 0
            
            # Generate hotspots
            hotspots = []
            for _ in range(max(1, int(zone["current_users"] / 100))):
                hotspots.append({
                    "x": random.uniform(20, 80),
                    "y": random.uniform(20, 80),
                    "intensity": random.uniform(0.3, 1.0) * density
                })
            
            heatmap_data.append({
                "zone_id": zone_id,
                "zone_name": zone["name"],
                "density": density,
                "user_count": zone["current_users"],
                "capacity": zone["capacity"],
                "hotspots": hotspots,
                "alerts": self._generate_zone_alerts(zone_id, density)
            })
        
        return {
            "timestamp": datetime.now().isoformat(),
            "zones": heatmap_data,
            "critical_zones": [z["zone_id"] for z in heatmap_data if z["density"] > 0.85],
            "queue_buildups": self._detect_queue_buildups(),
            "restroom_overload": self._detect_restroom_overload(),
            "blocked_corridors": self._detect_blocked_corridors()
        }

    def _generate_zone_alerts(self, zone_id: str, density: float) -> List[dict]:
        """Generate alerts for a zone"""
        alerts = []
        if density > 0.9:
            alerts.append({"type": "critical", "message": f"{zone_id}: Critical capacity"})
        elif density > 0.75:
            alerts.append({"type": "high", "message": f"{zone_id}: High congestion"})
        return alerts

    def _detect_queue_buildups(self) -> List[dict]:
        """Detect facilities with queue buildup"""
        buildups = []
        for f in self.facilities.get("food", []) + self.facilities.get("restrooms", []):
            if f.get("current_queue", 0) > 10:
                buildups.append({
                    "facility_id": f["id"],
                    "facility_name": f["name"],
                    "queue_length": f["current_queue"],
                    "wait_time": f["current_queue"] * 2
                })
        return buildups

    def _detect_restroom_overload(self) -> List[dict]:
        """Detect overloaded restrooms"""
        overload = []
        for r in self.facilities.get("restrooms", []):
            if r.get("current_queue", 0) > r.get("capacity", 20) * 0.8:
                overload.append({
                    "restroom_id": r["id"],
                    "name": r["name"],
                    "utilization": r["current_queue"] / r.get("capacity", 20)
                })
        return overload

    def _detect_blocked_corridors(self) -> List[dict]:
        """Detect potentially blocked corridors"""
        # Simulate detection
        if random.random() < 0.1:  # 10% chance of blocked corridor
            return [{"corridor": "South Wing Sec 12", "status": "blocked", "action": "redirect_flow"}]
        return []

    # ============ SMART BROADCASTS - FEATURE 8 ============

    def create_broadcast(self, sender_id: str, target_zones: List[str], message: str,
                        priority: str = "normal", broadcast_type: str = "general") -> dict:
        """Create targeted zone broadcast"""
        broadcast_id = f"BROADCAST-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Calculate recipients
        recipients = 0
        for zone_id in target_zones:
            if zone_id in self.stadium_zones:
                recipients += self.stadium_zones[zone_id]["current_users"]
        
        if "all" in target_zones:
            recipients = sum(z["current_users"] for z in self.stadium_zones.values())
        
        return {
            "broadcast_id": broadcast_id,
            "sender_id": sender_id,
            "target_zones": target_zones,
            "message": message,
            "priority": priority,
            "type": broadcast_type,
            "sent_at": datetime.now().isoformat(),
            "recipients_count": recipients
        }

    # ============ POST-EVENT EXIT PLANNER - FEATURE 10 ============

    def plan_post_event_exit(self, user_id: str, section: str, event_end_time: str = None) -> dict:
        """Plan optimal post-event exit"""
        
        # Stagger exits by section
        section_stagger = {
            "201-210": "20:05",
            "211-220": "20:08",
            "101-110": "20:02",
            "111-120": "20:05"
        }
        
        section_prefix = section[:3] if section else "201"
        stagger_time = section_stagger.get(section_prefix, "20:10")
        
        # Find least congested exit
        exits = [
            {"name": "North Gate Exit", "congestion": random.uniform(0.2, 0.8)},
            {"name": "South Gate Exit", "congestion": random.uniform(0.2, 0.8)},
            {"name": "East Gate Exit", "congestion": random.uniform(0.2, 0.8)},
            {"name": "West Gate Exit", "congestion": random.uniform(0.2, 0.8)}
        ]
        exits.sort(key=lambda x: x["congestion"])
        
        return {
            "recommended_exit": exits[0]["name"],
            "stagger_time": stagger_time,
            "congestion_at_exit": exits[0]["congestion"],
            "alternative_exits": [e["name"] for e in exits[1:]],
            "parking_guidance": "Parking Lot B is 5 mins walk from North Gate" if section_prefix in ["101-110"] else "Parking Lot A is 7 mins walk from East Gate",
            "transit_guidance": "Shuttle to Metro Station A leaves every 10 mins from South Gate"
        }

    # ============ CROWD MOOD SCORE - CREATIVE FEATURE 1 ============

    def calculate_crowd_mood(self, zone_id: str) -> float:
        """Calculate crowd mood score for a zone"""
        zone = self.stadium_zones.get(zone_id)
        if not zone:
            return 50.0
        
        density = zone["current_users"] / zone["capacity"] if zone["capacity"] > 0 else 0
        
        # Mood decreases with density and increases with flow rate
        flow_rate = random.uniform(0.5, 2.0)  # people per second
        mood = (1 - density) * 50 + flow_rate * 25
        return round(max(0, min(100, mood)), 1)

    # ============ FOOD ORDERING - CREATIVE FEATURE 5 ============

    def predict_food_timing(self, user_location: List[float], stall_id: str = None) -> List[FoodPrediction]:
        """Predict best food ordering timing"""
        predictions = []
        
        for stall in self.facilities.get("food", []):
            if stall_id and stall["id"] != stall_id:
                continue
            
            current_wait = stall.get("current_queue", 0) * 2
            # Predict wait at arrival (assuming 5 min walk)
            predicted_wait = max(0, current_wait - 5 + random.randint(0, 5))
            
            savings = current_wait - predicted_wait if predicted_wait < current_wait else 0
            
            recommendation = "Order now" if savings > 3 else "Wait or try another stall"
            
            predictions.append(FoodPrediction(
                stall_id=stall["id"],
                stall_name=stall["name"],
                current_wait=current_wait,
                predicted_wait_at_arrival=predicted_wait,
                recommendation=recommendation,
                savings_if_order_now=savings
            ))
        
        return predictions

    # ============ LOST PERSON ASSISTANCE - CREATIVE FEATURE 6 ============

    def activate_sos_beacon(self, user_id: str, location: List[float], 
                           beacon_type: str) -> SOSResponse:
        """Activate SOS beacon for lost person assistance"""
        beacon_id = f"SOS-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Find nearest staff
        nearest_staff = [
            {"staff_id": "staff_1", "distance": random.randint(50, 200), "eta": random.randint(1, 5)},
            {"staff_id": "staff_2", "distance": random.randint(100, 300), "eta": random.randint(2, 8)}
        ]
        nearest_staff.sort(key=lambda x: x["eta"])
        
        instructions = {
            "lost_child": "Stay at current location. Staff will arrive to assist. Do not move from this spot.",
            "separated": "Move to nearest safe zone (marked in app). Group members will be notified.",
            "medical_emergency": "Stay still. Medical staff dispatched. Help is 3-5 minutes away."
        }
        
        self.sos_beacons[beacon_id] = {
            "user_id": user_id,
            "location": location,
            "type": beacon_type,
            "timestamp": datetime.now().isoformat()
        }
        
        return SOSResponse(
            beacon_id=beacon_id,
            status="active",
            nearest_staff=nearest_staff[:2],
            instructions=instructions.get(beacon_type, "Stay at current location. Help is on the way.")
        )

    # ============ VOICE AI ============

    async def get_ai_response(self, query: str, context: dict = None) -> VoiceResponse:
        """Get AI response for voice queries"""
        if not self.client:
            return VoiceResponse(
                response="AI service unavailable. Please try again later.",
                action_items=None
            )
        
        # Build context-aware prompt
        context_str = ""
        if context:
            context_str = f"User is in section {context.get('section', 'unknown')}, "
            context_str += f"zone {context.get('zone_id', 'unknown')}. "
        
        system_prompt = f"""You are a Smart Stadium AI Assistant for a large sports venue. 
        {context_str}
        Help fans with:
        - Finding routes to seats, restrooms, food, exits
        - Wait times at facilities
        - Crowd congestion levels
        - Emergency information
        - Accessibility needs
        
        Keep responses concise, friendly, and actionable. Use simple language.
        If user asks about crowd levels, mention specific zones and times.
        If user needs help, provide specific directions and ETA."""

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                model="llama-3.1-8b-instant",
            )
            
            response_text = chat_completion.choices[0].message.content
            
            # Extract action items if applicable
            action_items = []
            if "gate" in query.lower():
                action_items.append({"type": "navigation", "action": "show_gate_routes"})
            if "restroom" in query.lower():
                action_items.append({"type": "facility", "action": "show_nearest_restroom"})
            if "food" in query.lower():
                action_items.append({"type": "facility", "action": "show_food_options"})
                
            return VoiceResponse(response=response_text, action_items=action_items if action_items else None)
            
        except Exception as e:
            return VoiceResponse(
                response=f"I apologize, I encountered an error: {str(e)}. Please try again.",
                action_items=None
            )

    # ============ UPDATE STADIUM DATA ============

    def update_zone_users(self, zone_id: str, user_count: int):
        """Update current user count for a zone"""
        if zone_id in self.stadium_zones:
            self.stadium_zones[zone_id]["current_users"] = max(0, min(
                self.stadium_zones[zone_id]["capacity"],
                user_count
            ))

    def update_facility_queue(self, facility_id: str, queue_length: int):
        """Update facility queue length"""
        for facility_type in self.facilities:
            for f in self.facilities[facility_type]:
                if f["id"] == facility_id:
                    f["current_queue"] = queue_length
                    return

ai_service = AIService()
