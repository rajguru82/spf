"""
sentiment.py — Sentiment Analysis using HuggingFace Transformers
Model: distilbert-base-uncased-finetuned-sst-2-english
Returns: {"label": "POSITIVE"/"NEGATIVE", "score": float}
"""

from typing import Dict

# Lazy-loaded pipeline — only initialized on first call
_pipeline = None


def _get_pipeline():
    """Load the sentiment pipeline once and cache it."""
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        print("[nlp-core] Loading sentiment model (distilbert)...")
        _pipeline = pipeline(
            "sentiment-analysis",
            model="distilbert-base-uncased-finetuned-sst-2-english"
        )
        print("[nlp-core] Sentiment model ready.")
    return _pipeline


def sentiment(text: str) -> Dict[str, object]:
    """
    Analyze the sentiment of a given text string.

    Args:
        text: Input text to analyze.

    Returns:
        dict with keys:
            - "label": "POSITIVE" or "NEGATIVE"
            - "score": confidence score between 0.0 and 1.0

    Example:
        >>> sentiment("This is amazing!")
        {"label": "POSITIVE", "score": 0.9998}
    """
    if not text or not text.strip():
        raise ValueError("Input text must not be empty.")

    pipe = _get_pipeline()
    result = pipe(text[:512])[0]  # truncate to model max length

    return {
        "label": result["label"],
        "score": round(result["score"], 4)
    }
