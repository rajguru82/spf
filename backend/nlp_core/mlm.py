"""
mlm.py — Masked Language Modeling using BERT
Model: bert-base-uncased
Predicts the best word(s) for a [MASK] token in a sentence.
"""

from typing import List, Dict

_pipeline = None


def _get_pipeline():
    """Load the fill-mask pipeline once and cache it."""
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        print("[nlp-core] Loading MLM model (bert-base-uncased)...")
        _pipeline = pipeline(
            "fill-mask",
            model="bert-base-uncased"
        )
        print("[nlp-core] MLM model ready.")
    return _pipeline


def fill_mask(text: str, top_k: int = 5) -> List[Dict[str, object]]:
    """
    Predict the best word(s) to fill a [MASK] token in a sentence.

    Args:
        text:  Input sentence containing exactly one [MASK] token.
        top_k: Number of top predictions to return (default: 5).

    Returns:
        List of dicts sorted by score, each with:
            - "word":  predicted word
            - "score": confidence score (0.0 – 1.0)
            - "sequence": full sentence with mask filled

    Example:
        >>> fill_mask("The patient has [MASK] pain in the chest")
        [
            {"word": "severe",  "score": 0.43, "sequence": "the patient has severe pain..."},
            {"word": "chronic", "score": 0.21, "sequence": "..."},
        ]
    """
    if not text or not text.strip():
        raise ValueError("Input text must not be empty.")
    if "[MASK]" not in text:
        raise ValueError("Text must contain exactly one [MASK] token.")

    pipe = _get_pipeline()
    results = pipe(text, top_k=top_k)

    return [
        {
            "word": r["token_str"].strip(),
            "score": round(r["score"], 4),
            "sequence": r["sequence"]
        }
        for r in results
    ]
