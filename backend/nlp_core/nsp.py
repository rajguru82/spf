"""
nsp.py — Next Sentence Prediction using BERT
Model: bert-base-uncased
Predicts if sentence B logically follows sentence A.
"""

from typing import Dict

_model = None
_tokenizer = None


def _load():
    """Load the BERT NSP model and tokenizer once and cache them."""
    global _model, _tokenizer
    if _model is None:
        from transformers import BertTokenizer, BertForNextSentencePrediction
        print("[nlp-core] Loading NSP model (bert-base-uncased)...")
        _tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
        _model = BertForNextSentencePrediction.from_pretrained("bert-base-uncased")
        _model.eval()  # set to inference mode
        print("[nlp-core] NSP model ready.")
    return _tokenizer, _model


def next_sentence(sentence_a: str, sentence_b: str) -> Dict[str, object]:
    """
    Predict whether sentence B logically follows sentence A.
    Uses BERT's Next Sentence Prediction head.

    Args:
        sentence_a: The first sentence (context).
        sentence_b: The second sentence (candidate continuation).

    Returns:
        dict with keys:
            - "follows":    True if B follows A, False otherwise
            - "confidence": confidence score for the prediction (0.0 – 1.0)
            - "label":      "FOLLOWS" or "UNRELATED"

    Example:
        >>> next_sentence(
        ...     "Patient has chest pain.",
        ...     "He needs a cardiologist."
        ... )
        {"follows": True, "confidence": 0.97, "label": "FOLLOWS"}

        >>> next_sentence(
        ...     "Patient has chest pain.",
        ...     "Cricket is popular in India."
        ... )
        {"follows": False, "confidence": 0.91, "label": "UNRELATED"}
    """
    if not sentence_a or not sentence_a.strip():
        raise ValueError("sentence_a must not be empty.")
    if not sentence_b or not sentence_b.strip():
        raise ValueError("sentence_b must not be empty.")

    import torch
    tokenizer, model = _load()

    # Tokenize both sentences together as a sentence pair
    inputs = tokenizer(
        sentence_a,
        sentence_b,
        return_tensors="pt",
        truncation=True,
        max_length=512,
        padding=True
    )

    # Run inference without computing gradients (faster)
    with torch.no_grad():
        outputs = model(**inputs)

    # logits[:, 0] = IsNextSentence probability
    # logits[:, 1] = NotNextSentence probability
    probs = torch.softmax(outputs.logits, dim=1)[0]
    follows = bool(probs[0] > probs[1])
    confidence = round(float(probs[0] if follows else probs[1]), 4)

    return {
        "follows": follows,
        "confidence": confidence,
        "label": "FOLLOWS" if follows else "UNRELATED"
    }
