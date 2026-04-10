"""
listings.py — CRUD routes for food listings
Endpoints:
    POST /listings/create
    GET  /listings/nearby
    GET  /listings/{id}
    POST /listings/reserve
    GET  /listings/all
    PATCH /listings/{id}/status
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import FoodListing, Reservation
from app.schemas import (
    ListingCreate, ListingOut, ListingWithDistance,
    ReservationCreate, ReservationOut,
)
from app.services.nlp_service import process_listing_text
from app.services.matching import rank_listings
from app.utils.geo import resolve_coordinates
from app.websocket.manager import manager

router = APIRouter(prefix="/listings", tags=["Listings"])


# ─── Create Listing ───────────────────────────────────────────────────────────

@router.post("/create", response_model=ListingOut, status_code=201)
async def create_listing(payload: ListingCreate, db: Session = Depends(get_db)):
    """
    Accept raw food description text, run NLP pipeline,
    store structured listing, and broadcast via WebSocket.
    """
    # Run NLP
    try:
        nlp_data = process_listing_text(payload.raw_text)
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"NLP processing failed: {str(e)}")

    # Resolve GPS coordinates
    final_lat, final_lon = resolve_coordinates(
        payload.latitude,
        payload.longitude,
        nlp_data.get("location"),
    )

    listing = FoodListing(
        raw_text=payload.raw_text,
        food_type=nlp_data["food_type"],
        quantity=nlp_data["quantity"],
        expiry_time=nlp_data["expiry_time"],
        location_text=nlp_data["location"],
        intent=nlp_data["intent"],
        priority=nlp_data["priority"],
        latitude=final_lat,
        longitude=final_lon,
        donor_name=payload.donor_name,
        donor_id=payload.donor_id,
        image_url=payload.image_url,
        status="available",
    )

    db.add(listing)
    db.commit()
    db.refresh(listing)

    # Broadcast to all WebSocket clients
    await manager.broadcast("new_listing", {
        "id":         listing.id,
        "food_type":  listing.food_type,
        "quantity":   listing.quantity,
        "priority":   listing.priority,
        "expiry_time": listing.expiry_time,
        "location":   listing.location_text,
        "donor_name": listing.donor_name,
        "created_at": str(listing.created_at),
    })

    return listing


# ─── Get Nearby Listings ──────────────────────────────────────────────────────

@router.get("/nearby", response_model=List[ListingWithDistance])
def get_nearby_listings(
    latitude: float = Query(..., description="User GPS latitude"),
    longitude: float = Query(..., description="User GPS longitude"),
    radius_km: float = Query(10.0, description="Search radius in km"),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db),
):
    """Return available listings sorted by distance + urgency + expiry score."""
    listings = db.query(FoodListing).filter(FoodListing.status == "available").all()
    ranked = rank_listings(listings, latitude, longitude, radius_km)
    return ranked[:limit]


# ─── Get All Listings ─────────────────────────────────────────────────────────

@router.get("/all", response_model=List[ListingOut])
def get_all_listings(
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    """Return all listings, optionally filtered by status."""
    q = db.query(FoodListing)
    if status:
        q = q.filter(FoodListing.status == status)
    return q.order_by(FoodListing.created_at.desc()).limit(limit).all()


# ─── Get Single Listing ───────────────────────────────────────────────────────

@router.get("/{listing_id}", response_model=ListingOut)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = db.query(FoodListing).filter(FoodListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing


# ─── Reserve a Listing ────────────────────────────────────────────────────────

@router.post("/reserve", response_model=ReservationOut, status_code=201)
async def reserve_listing(payload: ReservationCreate, db: Session = Depends(get_db)):
    """Mark a listing as reserved and create a reservation record."""
    listing = db.query(FoodListing).filter(FoodListing.id == payload.listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    if listing.status != "available":
        raise HTTPException(status_code=409, detail=f"Listing is already {listing.status}")

    listing.status = "reserved"
    listing.reserved_by = payload.user_id

    reservation = Reservation(
        listing_id=payload.listing_id,
        user_id=payload.user_id,
        user_name=payload.user_name,
        user_phone=payload.user_phone,
        status="confirmed",
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)

    # Broadcast reservation event
    await manager.broadcast("listing_reserved", {
        "listing_id":  listing.id,
        "food_type":   listing.food_type,
        "reserved_by": payload.user_name,
    })

    return reservation


# ─── Update Listing Status ────────────────────────────────────────────────────

@router.patch("/{listing_id}/status", response_model=ListingOut)
def update_status(
    listing_id: int,
    status: str = Query(..., description="New status: available|reserved|collected|expired"),
    db: Session = Depends(get_db),
):
    valid = {"available", "reserved", "collected", "expired"}
    if status not in valid:
        raise HTTPException(status_code=400, detail=f"Invalid status. Choose from: {valid}")

    listing = db.query(FoodListing).filter(FoodListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")

    listing.status = status
    db.commit()
    db.refresh(listing)
    return listing
