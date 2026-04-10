"""
models.py — SQLAlchemy ORM models
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
import enum
from app.database import Base


class IntentEnum(str, enum.Enum):
    donation = "donation"
    selling  = "selling"
    unknown  = "unknown"


class PriorityEnum(str, enum.Enum):
    critical = "critical"
    high     = "high"
    medium   = "medium"
    low      = "low"


class StatusEnum(str, enum.Enum):
    available = "available"
    reserved  = "reserved"
    collected = "collected"
    expired   = "expired"


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    name          = Column(String(120), nullable=False)
    email         = Column(String(200), unique=True, index=True, nullable=False)
    phone         = Column(String(20),  nullable=True)
    password_hash = Column(String(256), nullable=False)

    # Role: "ngo" | "restaurant" | "volunteer" | "buyer"
    role          = Column(String(30),  default="buyer")

    # NGO: unique registration number issued by govt
    ngo_reg_number = Column(String(100), unique=True, nullable=True, index=True)

    # Restaurant: FSSAI licence number
    fssai_number   = Column(String(100), unique=True, nullable=True, index=True)

    is_verified   = Column(Boolean, default=False)
    latitude      = Column(Float,   nullable=True)
    longitude     = Column(Float,   nullable=True)
    created_at    = Column(DateTime, default=datetime.utcnow)


class FoodListing(Base):
    __tablename__ = "food_listings"

    id           = Column(Integer, primary_key=True, index=True)
    raw_text     = Column(Text,    nullable=False)
    food_type    = Column(String(200), nullable=True)
    quantity     = Column(String(100), nullable=True)
    expiry_time  = Column(String(200), nullable=True)
    location_text= Column(String(300), nullable=True)
    intent       = Column(String(30),  default="donation")
    priority     = Column(String(20),  default="medium")
    latitude     = Column(Float,   nullable=True, default=0.0)
    longitude    = Column(Float,   nullable=True, default=0.0)
    status       = Column(String(20),  default="available")
    donor_id     = Column(Integer, nullable=True)
    donor_name   = Column(String(120), nullable=True)
    reserved_by  = Column(Integer, nullable=True)
    image_url    = Column(String(500), nullable=True)
    created_at   = Column(DateTime, default=datetime.utcnow)
    updated_at   = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Reservation(Base):
    __tablename__ = "reservations"

    id          = Column(Integer, primary_key=True, index=True)
    listing_id  = Column(Integer, nullable=False)
    user_id     = Column(Integer, nullable=True)
    user_name   = Column(String(120), nullable=True)
    user_phone  = Column(String(20),  nullable=True)
    status      = Column(String(20),  default="pending")
    created_at  = Column(DateTime, default=datetime.utcnow)
