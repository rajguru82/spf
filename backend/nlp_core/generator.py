"""
generator.py — Hindi Alert Generation
Strategy: Smart template engine (instant, no GPU) with optional
          generative model upgrade (Gemma-3 1B) when available.

Returns a WhatsApp-ready Hindi alert for the farmer.
"""

from typing import Dict, Optional

_gen_pipeline = None
USE_GENERATIVE = False  # Flip to True if you have 8GB+ RAM


# ── Template engine (default, always works) ──────────────────────────────────

STAGE_OPENERS = {
    "fresh":             "आपकी फसल अभी ताज़ी है।",
    "early spoilage":    "आपकी फसल में हल्का बदलाव शुरू हो रहा है।",
    "moderate spoilage": "सावधान! आपकी फसल खराब होने लगी है।",
    "severe spoilage":   "तुरंत बेचें! फसल बहुत ज़्यादा खराब हो रही है।",
}

ACTION_LINES = {
    "sell_now":  "अभी {crop} को नज़दीकी मंडी में बेच दें — {price} मिल सकता है।",
    "reroute":   "{crop} को कोल्ड स्टोरेज या FPO से संपर्क करके भेजें।",
    "store":     "{crop} को छाया में और हवादार जगह रखें, जल्दी बेचने की कोशिश करें।",
}

URGENCY_SUFFIX = {
    "HIGH":   "देरी मत करें — {hours} घंटे में बेचना ज़रूरी है।",
    "MEDIUM": "अगले {hours} घंटों में बेचने की कोशिश करें।",
    "LOW":    "अगले {hours} घंटों तक फसल सुरक्षित रह सकती है।",
}

CROP_HINDI = {
    "tomato": "टमाटर", "onion": "प्याज", "potato": "आलू",
    "spinach": "पालक", "cauliflower": "फूलगोभी", "cabbage": "पत्तागोभी",
    "banana": "केला", "mango": "आम", "wheat": "गेहूं", "rice": "चावल",
}


def _template_alert(
    crop: str,
    stage: str,
    action: str,
    price: str,
    hours_left: int,
    urgency: str,
) -> str:
    crop_hi  = CROP_HINDI.get(crop.lower(), crop)
    opener   = STAGE_OPENERS.get(stage, STAGE_OPENERS["early spoilage"])
    act_tmpl = ACTION_LINES.get(action, ACTION_LINES["sell_now"])
    urg_tmpl = URGENCY_SUFFIX.get(urgency, URGENCY_SUFFIX["MEDIUM"])

    line1 = act_tmpl.format(crop=crop_hi, price=price)
    line2 = urg_tmpl.format(hours=hours_left)

    return f"{opener} {line1} {line2}"


# ── Optional: generative model (Gemma-3 1B) ──────────────────────────────────

def _get_gen_pipeline():
    global _gen_pipeline
    if _gen_pipeline is None:
        from transformers import pipeline
        print("[master-weapon] Loading generative model (gemma-3-1b-it)...")
        _gen_pipeline = pipeline(
            "text-generation",
            model="google/gemma-3-1b-it",
            max_new_tokens=100,
            do_sample=True,
            temperature=0.7,
            return_full_text=False,   # only return the generated part, not the prompt
        )
        print("[master-weapon] Generative model ready.")
    return _gen_pipeline


def _generative_alert(crop: str, stage: str, price: str,
                       hours_left: int, action: str) -> str:
    prompt = (
        f"Write a 2-sentence WhatsApp message in Hindi for a farmer.\n"
        f"Crop: {crop}, Condition: {stage}, Estimated price: {price}, "
        f"Hours left: {hours_left}, Recommended action: {action}.\n"
        f"Message:"
    )
    pipe   = _get_gen_pipeline()
    output = pipe(prompt)[0]["generated_text"]
    return output.strip()


# ── Public API ────────────────────────────────────────────────────────────────

def generate_alert(
    crop: str,
    stage: str,
    action: str,
    price: str,
    hours_left: int,
    urgency: str = "MEDIUM",
    use_generative: Optional[bool] = None,
) -> Dict:
    """
    Generate a WhatsApp-ready Hindi alert for the farmer.

    Args:
        crop:          Crop name in English (e.g. "tomato").
        stage:         Spoilage stage label.
        action:        One of "sell_now", "reroute", "store".
        price:         Price estimate string (e.g. "₹15/kg").
        hours_left:    Estimated marketable hours remaining.
        urgency:       "HIGH", "MEDIUM", or "LOW".
        use_generative: Override global USE_GENERATIVE flag.

    Returns:
        dict with keys:
            - "hindi_alert": str  — WhatsApp-ready Hindi message
            - "method":      str  — "template" or "generative"

    Example:
        >>> generate_alert("tomato", "moderate spoilage",
        ...                "sell_now", "₹15/kg", 12, "HIGH")
        {
          "hindi_alert": "सावधान! आपकी फसल खराब होने लगी है। ...",
          "method": "template"
        }
    """
    if not crop:
        raise ValueError("crop must not be empty.")

    use_gen = use_generative if use_generative is not None else USE_GENERATIVE

    if use_gen:
        try:
            alert  = _generative_alert(crop, stage, price, hours_left, action)
            method = "generative"
        except Exception as e:
            print(f"[master-weapon] Generative model failed ({e}), falling back to template.")
            alert  = _template_alert(crop, stage, action, price, hours_left, urgency)
            method = "template-fallback"
    else:
        alert  = _template_alert(crop, stage, action, price, hours_left, urgency)
        method = "template"

    return {
        "hindi_alert": alert,
        "method":      method,
    }
