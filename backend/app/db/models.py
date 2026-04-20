from sqlalchemy import Column, String, Float, Integer, DateTime, Boolean, Text, Enum, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base
from datetime import datetime
import enum

class User(Base):
    __tablename__ = "users"

    user_id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)
    role = Column(String)  # "visitor", "staff", "admin"
    accessibility_needs = Column(Text, nullable=True)
    reward_points = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    locations = relationship("UserLocation", back_populates="user")
    emergencies = relationship("Emergency", back_populates="user")

class UserLocation(Base):
    __tablename__ = "user_locations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.user_id"))
    x = Column(Float)
    y = Column(Float)
    zone_id = Column(String)  # Section, row, seat info
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationship
    user = relationship("User", back_populates="locations")

class CrowdData(Base):
    __tablename__ = "crowd_data"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_count = Column(Integer)
    density_score = Column(Float)  # 0-1
    congestion_level = Column(String)  # Low, Medium, High
    avg_speed = Column(Float, nullable=True)

class PredictionModel(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    time_of_day = Column(String)
    predicted_congestion = Column(String)
    confidence_score = Column(Float)
    accuracy_feedback = Column(Boolean, nullable=True)

class Emergency(Base):
    __tablename__ = "emergencies"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.user_id"))
    emergency_type = Column(String)  # Medical, Fire, Crowd, Other
    location_x = Column(Float)
    location_y = Column(Float)
    description = Column(Text, nullable=True)
    status = Column(String, default="reported")  # reported, acknowledged, responded, resolved
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # Relationship
    user = relationship("User", back_populates="emergencies")

class Reward(Base):
    __tablename__ = "rewards"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    points = Column(Integer)
    reason = Column(String)  # "low_crowd_route", "accessibility_routing", etc
    created_at = Column(DateTime, default=datetime.utcnow)

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    event_name = Column(String)
    event_date = Column(DateTime)
    expected_capacity = Column(Integer)
    current_occupancy = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
