"""
vision.py — Crop Visual Analysis using BLIP (Salesforce)
Model: Salesforce/blip-image-captioning-base
Returns spoilage stage, visual description, and confidence from a crop photo.

Install deps (already in requirements):
    pip install transformers pillow torch
"""

from typing import Dict
import io
import base64

_processor = None
_model = None

SPOILAGE_QUESTIONS = [
    "What is the condition of this crop?",
    "Is this food fresh or spoiled?",
    "Describe the color and texture of this produce.",
]

STAGE_KEYWORDS = {
    "severe spoilage": ["rotten", "mold", "black", "decompos", "bad", "spoil", "decay", "rot"],
    "moderate spoilage": ["brown", "soft", "bruise", "damaged", "wilted", "wither", "yellow"],
    "early spoilage": ["slight", "minor", "beginning", "starting", "little", "pale"],
    "fresh":          ["fresh", "green", "firm", "healthy", "good", "bright", "crisp"],
}


def _get_model():
    """Lazy-load BLIP processor and model on first call (~900MB download)."""
    global _processor, _model
    if _processor is None or _model is None:
        from transformers import BlipProcessor, BlipForConditionalGeneration
        print("[master-weapon] Loading vision model (blip-image-captioning-base)...")
        _processor = BlipProcessor.from_pretrained(
            "Salesforce/blip-image-captioning-base"
        )
        _model = BlipForConditionalGeneration.from_pretrained(
            "Salesforce/blip-image-captioning-base"
        )
        print("[master-weapon] Vision model ready.")
    return _processor, _model


def _infer_stage(caption: str) -> tuple[str, float]:
    """Map BLIP caption text to a spoilage stage label + rough confidence.
    Scores ALL stages and returns the one with the most keyword matches.
    On a tie, the worse (earlier in dict) stage wins.
    """
    text = caption.lower()
    best_stage, best_conf, best_matches = "early spoilage", 0.50, 0
    for stage, keywords in STAGE_KEYWORDS.items():
        matches = sum(1 for kw in keywords if kw in text)
        if matches > best_matches:
            best_matches = matches
            best_stage = stage
            best_conf = min(0.55 + matches * 0.12, 0.95)
    return best_stage, round(best_conf, 2)


def analyze_image(image_b64: str, crop_hint: str = "crop") -> Dict:
    """
    Analyze a crop photo and return spoilage stage + visual description.

    Args:
        image_b64:  Base64-encoded image string (JPEG or PNG).
        crop_hint:  Optional crop name to guide captioning (e.g. "tomato").

    Returns:
        dict with keys:
            - "visual_description": str  — BLIP caption
            - "stage":              str  — inferred spoilage stage
            - "confidence":         float
            - "model":              str

    Example:
        >>> analyze_image(b64_str, crop_hint="tomato")
        {
          "visual_description": "a pile of soft bruised tomatoes with brown spots",
          "stage": "moderate spoilage",
          "confidence": 0.79,
          "model": "blip-image-captioning-base"
        }
    """
    if not image_b64:
        raise ValueError("image_b64 must not be empty.")

    from PIL import Image

    # Validate and decode base64 → PIL image
    try:
        img_bytes = base64.b64decode(image_b64)
    except Exception:
        raise ValueError(
            "image_b64 must be a valid base64-encoded image string. "
            "Encode your image with: base64.b64encode(open('img.jpg','rb').read()).decode()"
        )
    try:
        image = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    except Exception:
        raise ValueError("Could not decode image. Make sure it is a valid JPEG or PNG.")

    processor, model = _get_model()

    # Conditional captioning — guide BLIP with crop context
    prompt = f"Question: What is the spoilage condition of this {crop_hint}? Answer:"
    inputs = processor(image, prompt, return_tensors="pt")

    import torch
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=60)

    caption = processor.decode(out[0], skip_special_tokens=True).strip()

    stage, confidence = _infer_stage(caption)

    return {
        "visual_description": caption,
        "stage":              stage,
        "confidence":         confidence,
        "model":              "blip-image-captioning-base",
    }
