"""
schemas.py — Pydantic schemas for request/response validation
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


# ─── User Schemas ────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    role: str = "buyer"
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str]
    role: str
    latitude: Optional[float]
    longitude: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Listing Schemas ─────────────────────────────────────────────────────────

class ListingCreate(BaseModel):
    raw_text: str = Field(..., min_length=5, description="Free-form text describing the food")
    latitude: Optional[float] = Field(None, description="Donor GPS latitude")
    longitude: Optional[float] = Field(None, description="Donor GPS longitude")
    donor_name: Optional[str] = None
    donor_id: Optional[int] = None
    image_url: Optional[str] = None


class NLPResult(BaseModel):
    food_type: str
    quantity: str
    expiry_time: str
    location: str
    intent: str
    priority: str


class ListingOut(BaseModel):
    id: int
    raw_text: str
    food_type: Optional[str]
    quantity: Optional[str]
    expiry_time: Optional[str]
    location_text: Optional[str]
    intent: Optional[str]
    priority: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    status: str
    donor_name: Optional[str]
    image_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ListingWithDistance(ListingOut):
    distance_km: Optional[float] = None
    score: Optional[float] = None


# ─── Reservation Schemas ─────────────────────────────────────────────────────

class ReservationCreate(BaseModel):
    listing_id: int
    user_name: str
    user_phone: Optional[str] = None
    user_id: Optional[int] = None


class ReservationOut(BaseModel):
    id: int
    listing_id: int
    user_name: str
    user_phone: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Nearby Query ────────────────────────────────────────────────────────────

class NearbyQuery(BaseModel):
    latitude: float
    longitude: float
    radius_km: float = 10.0
    limit: int = 20
