"""
classifier.py — Zero-Shot Text Classification using HuggingFace Transformers
Model: facebook/bart-large-mnli
Returns: dict mapping each label to its probability score
"""

from typing import Dict, List

# Lazy-loaded pipeline — only initialized on first call
_pipeline = None


def _get_pipeline():
    """Load the zero-shot classification pipeline once and cache it."""
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        print("[nlp-core] Loading classifier model (bart-large-mnli)...")
        _pipeline = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli"
        )
        print("[nlp-core] Classifier model ready.")
    return _pipeline


def classify(text: str, labels: List[str]) -> Dict[str, float]:
    """
    Classify text into one or more of the provided custom labels.
    Uses zero-shot classification — no training required.

    Args:
        text:   The text to classify.
        labels: A list of candidate label strings, e.g. ["backend", "frontend"].

    Returns:
        dict mapping each label to its probability score (values sum to ~1.0).

    Example:
        >>> classify("Fix login bug", ["backend", "frontend", "devops"])
        {"backend": 0.81, "frontend": 0.12, "devops": 0.07}
    """
    if not text or not text.strip():
        raise ValueError("Input text must not be empty.")
    if not labels or len(labels) == 0:
        raise ValueError("At least one label must be provided.")

    pipe = _get_pipeline()

    # Run zero-shot classification
    result = pipe(text[:512], candidate_labels=labels)

    # Zip labels with scores and sort by score descending
    scored = {
        label: round(score, 4)
        for label, score in zip(result["labels"], result["scores"])
    }
    return dict(sorted(scored.items(), key=lambda x: x[1], reverse=True))
