"""
matching.py — Scoring and ranking food listings for a given user location.

Score formula:
    score = w_dist * dist_score + w_urgency * urgency_score + w_expiry * expiry_score

Higher score = better match (should be shown first).
"""

import math
from typing import List, Dict, Any, Optional


# ─── Scoring weights ─────────────────────────────────────────────────────────
WEIGHT_DISTANCE = 0.45
WEIGHT_URGENCY  = 0.35
WEIGHT_EXPIRY   = 0.20

# Priority → urgency score
PRIORITY_SCORES = {
    "critical": 1.0,
    "high":     0.75,
    "medium":   0.45,
    "low":      0.15,
}

# Expiry keyword → freshness score (higher = more urgency to collect)
EXPIRY_SCORES = {
    "1 hour":    1.00,
    "2 hour":    0.95,
    "3 hour":    0.90,
    "tonight":   0.85,
    "today":     0.80,
    "this evening": 0.80,
    "this morning": 0.75,
    "tomorrow":  0.50,
    "2 days":    0.30,
    "3 days":    0.20,
    "week":      0.05,
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Compute great-circle distance between two GPS coordinates (in km).
    Returns 0.0 if either coordinate is (0, 0) (no GPS set).
    """
    if not all([lat1, lon1, lat2, lon2]):
        return 0.0

    R = 6371.0  # Earth radius in km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _distance_score(distance_km: float, radius_km: float) -> float:
    """
    Inverse-linear distance score.
    0 km away → 1.0, radius_km away → 0.0
    """
    if distance_km <= 0:
        return 1.0
    if distance_km >= radius_km:
        return 0.0
    return round(1.0 - (distance_km / radius_km), 4)


def _expiry_score(expiry_str: Optional[str]) -> float:
    """Map expiry string to urgency score using keyword matching."""
    if not expiry_str:
        return 0.3
    expiry_lower = expiry_str.lower()
    for keyword, score in EXPIRY_SCORES.items():
        if keyword in expiry_lower:
            return score
    return 0.3


def score_listing(
    listing: Any,
    user_lat: float,
    user_lon: float,
    radius_km: float = 10.0,
) -> Dict[str, Any]:
    """
    Score a single listing relative to the user's position.

    Args:
        listing:    SQLAlchemy FoodListing ORM object
        user_lat:   User's GPS latitude
        user_lon:   User's GPS longitude
        radius_km:  Search radius in km

    Returns:
        dict with listing fields + distance_km + score
    """
    dist = haversine_km(user_lat, user_lon, listing.latitude or 0, listing.longitude or 0)

    d_score  = _distance_score(dist, radius_km)
    u_score  = PRIORITY_SCORES.get(listing.priority or "medium", 0.45)
    e_score  = _expiry_score(listing.expiry_time)

    total = (
        WEIGHT_DISTANCE * d_score +
        WEIGHT_URGENCY  * u_score +
        WEIGHT_EXPIRY   * e_score
    )

    return {
        "id":            listing.id,
        "raw_text":      listing.raw_text,
        "food_type":     listing.food_type,
        "quantity":      listing.quantity,
        "expiry_time":   listing.expiry_time,
        "location_text": listing.location_text,
        "intent":        listing.intent,
        "priority":      listing.priority,
        "latitude":      listing.latitude,
        "longitude":     listing.longitude,
        "status":        listing.status,
        "donor_name":    listing.donor_name,
        "image_url":     listing.image_url,
        "created_at":    listing.created_at,
        "distance_km":   round(dist, 3),
        "score":         round(total, 4),
    }


def rank_listings(
    listings: List[Any],
    user_lat: float,
    user_lon: float,
    radius_km: float = 10.0,
) -> List[Dict[str, Any]]:
    """
    Filter listings within radius and sort by composite score (descending).
    Critical/high priority items are always surfaced first.
    """
    scored = []
    for listing in listings:
        if listing.status != "available":
            continue
        data = score_listing(listing, user_lat, user_lon, radius_km)
        # Only include listings within radius (or those with no GPS set → include always)
        if data["distance_km"] <= radius_km or data["distance_km"] == 0.0:
            scored.append(data)

    # Sort: primary = score desc, secondary = priority tiers
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    scored.sort(
        key=lambda x: (
            priority_order.get(x.get("priority", "medium"), 2),
            -x["score"]
        )
    )
    return scored
