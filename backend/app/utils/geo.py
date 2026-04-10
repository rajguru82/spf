"""
geo.py — Geo utilities: geocoding fallback and coordinate validation
"""

import re
from typing import Optional, Tuple


# Known Indian city coordinates for demo/fallback geocoding
CITY_COORDS = {
    "mumbai":     (19.0760, 72.8777),
    "delhi":      (28.6139, 77.2090),
    "bangalore":  (12.9716, 77.5946),
    "bengaluru":  (12.9716, 77.5946),
    "kolkata":    (22.5726, 88.3639),
    "chennai":    (13.0827, 80.2707),
    "hyderabad":  (17.3850, 78.4867),
    "pune":       (18.5204, 73.8567),
    "jamshedpur": (22.8046, 86.2029),
    "ahmedabad":  (23.0225, 72.5714),
    "surat":      (21.1702, 72.8311),
    "jaipur":     (26.9124, 75.7873),
    "lucknow":    (26.8467, 80.9462),
    "chandigarh": (30.7333, 76.7794),
    "bhopal":     (23.2599, 77.4126),
    "nagpur":     (21.1458, 79.0882),
    "patna":      (25.5941, 85.1376),
    "indore":     (22.7196, 75.8577),
    "vadodara":   (22.3072, 73.1812),
    "coimbatore": (11.0168, 76.9558),
}


def lookup_city_coords(location_text: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Try to resolve a location string to (lat, lon) using the local lookup table.
    Returns (None, None) if not found.
    """
    if not location_text:
        return None, None
    lower = location_text.lower()
    for city, coords in CITY_COORDS.items():
        if city in lower:
            return coords
    return None, None


def validate_coords(lat: Optional[float], lon: Optional[float]) -> bool:
    """Check whether a lat/lon pair is within valid geographic bounds."""
    if lat is None or lon is None:
        return False
    return -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0


def resolve_coordinates(
    lat: Optional[float],
    lon: Optional[float],
    location_text: Optional[str],
) -> Tuple[float, float]:
    """
    Return the best available coordinates:
    1. Provided GPS coords (if valid)
    2. City lookup from location_text
    3. Default (0.0, 0.0)
    """
    if validate_coords(lat, lon):
        return lat, lon

    fallback_lat, fallback_lon = lookup_city_coords(location_text or "")
    if fallback_lat and fallback_lon:
        return fallback_lat, fallback_lon

    return 0.0, 0.0
