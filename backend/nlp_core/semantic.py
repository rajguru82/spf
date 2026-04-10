"""
semantic.py — Semantic Similarity & Ranking using Sentence Transformers
Model: all-MiniLM-L6-v2
Functions:
    match(text1, text2)          → cosine similarity score (float)
    rank(query, candidates[])    → candidates sorted by similarity score
"""

from typing import List, Dict, Union

# Lazy-loaded model — only initialized on first call
_model = None


def _get_model():
    """Load the sentence transformer model once and cache it."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        print("[nlp-core] Loading semantic model (all-MiniLM-L6-v2)...")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
        print("[nlp-core] Semantic model ready.")
    return _model


def _cosine_similarity(vec_a, vec_b) -> float:
    """Compute cosine similarity between two numpy vectors."""
    import numpy as np
    dot = np.dot(vec_a, vec_b)
    norm = np.linalg.norm(vec_a) * np.linalg.norm(vec_b)
    if norm == 0:
        return 0.0
    return float(dot / norm)


def match(text1: str, text2: str) -> float:
    """
    Compute semantic similarity between two text strings.
    Uses cosine similarity on sentence embeddings.

    Args:
        text1: First text string.
        text2: Second text string.

    Returns:
        Cosine similarity score between 0.0 (unrelated) and 1.0 (identical).

    Example:
        >>> match("ML engineer", "machine learning developer")
        0.87
    """
    if not text1 or not text2:
        raise ValueError("Both text1 and text2 must be non-empty strings.")

    model = _get_model()

    # Encode both texts into dense vectors
    embeddings = model.encode([text1, text2], normalize_embeddings=True)
    score = _cosine_similarity(embeddings[0], embeddings[1])

    return round(score, 4)


def rank(query: str, candidates: List[str]) -> List[Dict[str, Union[str, float]]]:
    """
    Rank a list of candidate strings by semantic similarity to a query.

    Args:
        query:      The reference text to compare against.
        candidates: List of strings to rank.

    Returns:
        List of dicts sorted by similarity score (highest first), each with:
            - "text":  the candidate string
            - "score": cosine similarity score

    Example:
        >>> rank("Python developer", ["React dev", "Django engineer", "Java programmer"])
        [
            {"text": "Django engineer", "score": 0.91},
            {"text": "React dev",       "score": 0.63},
            {"text": "Java programmer", "score": 0.58}
        ]
    """
    if not query or not query.strip():
        raise ValueError("Query must not be empty.")
    if not candidates or len(candidates) == 0:
        raise ValueError("Candidates list must not be empty.")

    model = _get_model()

    # Encode query + all candidates in one batch for efficiency
    all_texts = [query] + candidates
    embeddings = model.encode(all_texts, normalize_embeddings=True)

    query_vec = embeddings[0]
    candidate_vecs = embeddings[1:]

    # Score each candidate against the query
    results = []
    for text, vec in zip(candidates, candidate_vecs):
        score = _cosine_similarity(query_vec, vec)
        results.append({"text": text, "score": round(score, 4)})

    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)
    return results
