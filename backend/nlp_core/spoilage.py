"""
spoilage.py — Spoilage Score Fusion Engine
Combines outputs from NLP (classify + sentiment), vision, and weather
into a single spoilage risk score and recommended action.

No ML model — pure deterministic logic. Fast, no GPU needed.
"""

from typing import Dict, Optional


# Base marketable hours per spoilage stage (at 25°C, 60% humidity)
_BASE_HOURS = {
    "fresh":             72,
    "early spoilage":    36,
    "moderate spoilage": 14,
    "severe spoilage":   4,
}

_RISK_LEVEL = {
    "fresh":             "low",
    "early spoilage":    "medium",
    "moderate spoilage": "high",
    "severe spoilage":   "critical",
}

# Price drop multipliers by stage (% of ideal market price)
_PRICE_FACTOR = {
    "fresh":             1.00,
    "early spoilage":    0.80,
    "moderate spoilage": 0.55,
    "severe spoilage":   0.25,
}

# Base mandi prices per kg (₹) — rough Indian market estimates
_BASE_PRICES = {
    "tomato": 20, "onion": 15, "potato": 12, "spinach": 25,
    "cauliflower": 18, "cabbage": 10, "banana": 30, "mango": 60,
    "wheat": 22, "rice": 35,
}


def _pick_action(stage: str, urgency: str, hours_left: float) -> str:
    if stage == "severe spoilage" or hours_left <= 6:
        return "sell_now"
    if stage == "moderate spoilage" or urgency == "HIGH":
        return "sell_now"
    if stage == "early spoilage":
        return "reroute" if urgency == "HIGH" else "store"
    return "store"


def score(
    stage: str,
    temp_c: float,
    humidity: float,
    urgency: str            = "MEDIUM",
    visual_stage: Optional[str] = None,
    visual_confidence: float    = 0.0,
    crop: str               = "unknown",
) -> Dict:
    """
    Compute a unified spoilage risk score and recommendation.

    Args:
        stage:             NLP classify output stage label.
        temp_c:            Ambient temperature in Celsius.
        humidity:          Relative humidity percentage (0–100).
        urgency:           Sentiment-derived urgency ("HIGH"/"MEDIUM"/"LOW").
        visual_stage:      Optional vision model stage override.
        visual_confidence: Confidence of visual_stage (0.0–1.0).
        crop:              Crop name for price estimation.

    Returns:
        dict with keys:
            - "final_stage":    str    — reconciled spoilage stage
            - "risk_level":     str    — "low" / "medium" / "high" / "critical"
            - "hours_left":     int    — estimated marketable hours
            - "action":         str    — "sell_now" / "reroute" / "store"
            - "price_estimate": str    — e.g. "₹11–₹16/kg"
            - "temp_penalty":   float  — hours deducted due to heat
            - "humidity_note":  str    — humidity impact description

    Example:
        >>> score("early spoilage", 38, 72, urgency="HIGH",
        ...       visual_stage="moderate spoilage", visual_confidence=0.8,
        ...       crop="tomato")
    """
    # ── 1. Reconcile NLP stage vs vision stage ────────────────────────────────
    stage_order = list(_BASE_HOURS.keys())

    if visual_stage and visual_stage in stage_order and visual_confidence >= 0.65:
        # Vision overrides NLP when confidence is high enough
        nlp_idx    = stage_order.index(stage) if stage in stage_order else 1
        vision_idx = stage_order.index(visual_stage)
        # Always take the worse (higher) of the two
        final_idx  = max(nlp_idx, vision_idx)
    else:
        final_idx = stage_order.index(stage) if stage in stage_order else 1

    final_stage = stage_order[final_idx]

    # ── 2. Compute temperature penalty ───────────────────────────────────────
    temp_penalty = max(0.0, (temp_c - 25) * 0.6)

    # ── 3. Urgency multiplier ─────────────────────────────────────────────────
    urgency_mult = {"HIGH": 1.35, "MEDIUM": 1.0, "LOW": 0.85}.get(urgency, 1.0)

    # ── 4. Humidity note ──────────────────────────────────────────────────────
    if humidity > 80:
        humidity_note = "High humidity accelerating mold risk."
        hum_penalty   = 4
    elif humidity > 65:
        humidity_note = "Moderate humidity — ventilation recommended."
        hum_penalty   = 1
    else:
        humidity_note = "Low humidity — relatively safe for storage."
        hum_penalty   = 0

    # ── 5. Hours left ─────────────────────────────────────────────────────────
    base   = _BASE_HOURS[final_stage]
    hours  = max(2, (base - temp_penalty - hum_penalty) / urgency_mult)
    hours  = round(hours)

    # ── 6. Price estimate ─────────────────────────────────────────────────────
    base_price = _BASE_PRICES.get(crop.lower(), 20)
    factor     = _PRICE_FACTOR[final_stage]
    low_p      = round(base_price * factor * 0.85)
    high_p     = round(base_price * factor * 1.10)
    price_str  = f"₹{low_p}–₹{high_p}/kg"

    # ── 7. Action ─────────────────────────────────────────────────────────────
    action = _pick_action(final_stage, urgency, hours)

    return {
        "final_stage":    final_stage,
        "risk_level":     _RISK_LEVEL[final_stage],
        "hours_left":     hours,
        "action":         action,
        "price_estimate": price_str,
        "temp_penalty":   round(temp_penalty, 1),
        "humidity_note":  humidity_note,
    }
