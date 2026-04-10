"""
ner.py — Named Entity Recognition using spaCy
Model: en_core_web_md (medium English model)
Returns: list of {"text": str, "label": str} dicts
"""

from typing import List, Dict

# Lazy-loaded spaCy model — only initialized on first call
_nlp = None


def _get_nlp():
    """Load the spaCy model once and cache it."""
    global _nlp
    if _nlp is None:
        import spacy
        print("[nlp-core] Loading spaCy model (en_core_web_md)...")
        try:
            _nlp = spacy.load("en_core_web_md")
        except OSError:
            # Auto-download if model not found
            print("[nlp-core] Model not found. Downloading en_core_web_md...")
            from spacy.cli import download
            download("en_core_web_md")
            _nlp = spacy.load("en_core_web_md")
        print("[nlp-core] spaCy NER model ready.")
    return _nlp


def ner(text: str) -> List[Dict[str, str]]:
    """
    Extract named entities from text using spaCy.

    Entity types include:
        PERSON   — people's names
        ORG      — companies, institutions
        GPE      — countries, cities, states
        LOC      — non-GPE locations
        DATE     — absolute/relative dates
        SKILL    — (via custom rules if configured)
        PRODUCT  — products and objects
        EVENT    — named events

    Args:
        text: The text to extract entities from.

    Returns:
        List of dicts, each with:
            - "text":  the entity string
            - "label": entity type label

    Example:
        >>> ner("Rahul from Mumbai knows Python and React")
        [{"text": "Rahul", "label": "PERSON"}, {"text": "Mumbai", "label": "GPE"}]
    """
    if not text or not text.strip():
        raise ValueError("Input text must not be empty.")

    nlp = _get_nlp()
    doc = nlp(text)

    # Extract unique entities (deduplicate by text+label pair)
    seen = set()
    entities = []
    for ent in doc.ents:
        key = (ent.text.strip(), ent.label_)
        if key not in seen:
            seen.add(key)
            entities.append({
                "text": ent.text.strip(),
                "label": ent.label_
            })

    return entities
