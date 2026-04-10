"""
nlp_service.py — NLP pipeline with graceful fallback.
Uses nlp_core (spaCy + HuggingFace) when available; falls back to regex-only mode.
"""

import re
import sys
import os
from typing import Dict, Any

# Ensure nlp_core (in backend/) is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

# Try to import heavy NLP — fail gracefully so server still starts
_NLP_AVAILABLE = False
try:
    from nlp_core import ner, classify, sentiment, match
    _NLP_AVAILABLE = True
    print("[nlp_service] NLP core loaded successfully.")
except Exception as e:
    print(f"[nlp_service] WARNING: NLP core unavailable ({e}). Running in regex-only mode.")


# ─── Label sets ──────────────────────────────────────────────────────────────

INTENT_LABELS = ["donation", "selling", "exchange", "sharing"]

URGENCY_LABELS = [
    "extremely urgent, expires very soon",
    "urgent, expires today",
    "moderate urgency, expires tomorrow",
    "low urgency, plenty of time",
]

FOOD_LABELS = [
    "cooked meal", "raw vegetables", "fruits", "dairy products",
    "baked goods", "grains and rice", "packaged food", "beverages",
    "meat and protein", "snacks", "desserts", "mixed food",
]


# ─── Regex helpers (always available) ────────────────────────────────────────

def _extract_quantity(text: str) -> str:
    patterns = [
        r"\b(\d+[\s\-]*(kg|kgs|kilogram|kilograms|g|grams|lbs|lb|pounds))\b",
        r"\b(\d+[\s\-]*(plates?|boxes?|packets?|bags?|containers?|servings?|portions?))\b",
        r"\b(\d+[\s\-]*(litres?|liters?|ml|bottles?|cans?))\b",
        r"\b(a\s+few|several|some|many|lots?\s+of|plenty\s+of)\b",
        r"\b(\d+)\b",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(0).strip()
    return "unspecified"


def _extract_expiry(text: str, entities: list) -> str:
    date_ents = [e["text"] for e in entities if e["label"] in ("DATE", "TIME")]
    if date_ents:
        return date_ents[0]
    patterns = [
        r"\b(expires?\s+(?:in\s+)?\d+\s+hours?)\b",
        r"\b(expires?\s+(?:in\s+)?\d+\s+days?)\b",
        r"\b(today|tonight|tomorrow|this\s+evening|this\s+morning)\b",
        r"\b(by\s+\d{1,2}(?::\d{2})?\s*(?:am|pm)?)\b",
        r"\b(\d+\s*(?:hr|hrs|hour|hours)\s+left)\b",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(0).strip()
    return "not specified"


def _extract_location(text: str, entities: list) -> str:
    loc_ents = [e["text"] for e in entities if e["label"] in ("GPE", "LOC", "FAC")]
    if loc_ents:
        return ", ".join(loc_ents)
    m = re.search(r"\b(?:near|at|in|from|around)\s+([A-Z][a-zA-Z\s]{2,30})", text)
    if m:
        return m.group(1).strip()
    return "location not specified"


def _regex_intent(text: str) -> str:
    text_lower = text.lower()
    if any(w in text_lower for w in ["free", "donate", "donation", "giving", "give away", "no cost"]):
        return "donation"
    if any(w in text_lower for w in ["sell", "selling", "price", "₹", "rs.", "cost", "buy"]):
        return "selling"
    return "donation"


def _regex_food_type(text: str) -> str:
    text_lower = text.lower()
    food_map = {
        "rice": "grains and rice", "dal": "cooked meal", "biryani": "cooked meal",
        "roti": "baked goods", "bread": "baked goods", "vegetables": "raw vegetables",
        "fruits": "fruits", "milk": "dairy products", "paneer": "dairy products",
        "chicken": "meat and protein", "meat": "meat and protein", "snacks": "snacks",
        "juice": "beverages", "water": "beverages",
    }
    for keyword, food_type in food_map.items():
        if keyword in text_lower:
            return food_type
    return "food items"


def _regex_priority(text: str) -> str:
    text_lower = text.lower()
    if any(w in text_lower for w in ["urgent", "critical", "asap", "immediately", "1 hour", "2 hour", "expires in"]):
        return "high"
    if any(w in text_lower for w in ["today", "tonight", "this evening"]):
        return "high"
    if any(w in text_lower for w in ["tomorrow"]):
        return "medium"
    return "medium"


def _score_to_priority(urgency_scores: Dict[str, float], sentiment_label: str) -> str:
    top_label = max(urgency_scores, key=urgency_scores.get)
    if "extremely urgent" in top_label:
        return "critical"
    elif "urgent, expires today" in top_label:
        return "high"
    elif sentiment_label == "NEGATIVE" and urgency_scores.get(top_label, 0) > 0.5:
        return "high"
    elif "moderate" in top_label:
        return "medium"
    else:
        return "low"


def _get_food_type(food_scores: Dict[str, float], entities: list) -> str:
    product_ents = [e["text"] for e in entities if e["label"] in ("PRODUCT", "ORG", "NOUN")]
    if food_scores:
        top = max(food_scores, key=food_scores.get)
        if food_scores[top] > 0.15:
            return top
    if product_ents:
        return product_ents[0]
    return "food items"


# ─── Main NLP pipeline ───────────────────────────────────────────────────────

def process_listing_text(raw_text: str) -> Dict[str, Any]:
    """
    Full NLP pipeline. Uses AI models if available; falls back to regex.
    Always returns a complete dict with all required keys.
    """
    result = {
        "food_type": "food items",
        "quantity": "unspecified",
        "expiry_time": "not specified",
        "location": "location not specified",
        "intent": "donation",
        "priority": "medium",
    }

    # ── Regex-based extraction (always runs) ──────────────────────────────────
    result["quantity"] = _extract_quantity(raw_text)

    if not _NLP_AVAILABLE:
        # Pure regex fallback mode
        result["expiry_time"] = _extract_expiry(raw_text, [])
        result["location"] = _extract_location(raw_text, [])
        result["intent"] = _regex_intent(raw_text)
        result["food_type"] = _regex_food_type(raw_text)
        result["priority"] = _regex_priority(raw_text)
        return result

    # ── NLP-enhanced extraction ───────────────────────────────────────────────
    try:
        entities = ner(raw_text)
    except Exception:
        entities = []

    result["expiry_time"] = _extract_expiry(raw_text, entities)
    result["location"] = _extract_location(raw_text, entities)

    try:
        intent_scores = classify(raw_text, INTENT_LABELS)
        top_intent = max(intent_scores, key=intent_scores.get)
        sim_donation = match(top_intent, "giving away food for free")
        sim_selling  = match(top_intent, "selling food for money")
        result["intent"] = "donation" if sim_donation >= sim_selling else "selling"
    except Exception:
        result["intent"] = _regex_intent(raw_text)

    try:
        food_scores = classify(raw_text, FOOD_LABELS)
        result["food_type"] = _get_food_type(food_scores, entities)
    except Exception:
        result["food_type"] = _regex_food_type(raw_text)

    try:
        urgency_scores = classify(raw_text, URGENCY_LABELS)
        sent = sentiment(raw_text)
        sent_label = sent.get("label", "POSITIVE")
        result["priority"] = _score_to_priority(urgency_scores, sent_label)
    except Exception:
        result["priority"] = _regex_priority(raw_text)

    return result
