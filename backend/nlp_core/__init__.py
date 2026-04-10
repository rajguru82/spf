"""
nlp_core — Full-Stack NLP + Vision + Generation Engine
Exposes clean top-level imports for all capabilities.
All models use lazy loading — downloaded and cached only on first call.
"""

from nlp_core.sentiment  import sentiment
from nlp_core.classifier import classify
from nlp_core.ner        import ner
from nlp_core.semantic   import match, rank
from nlp_core.mlm        import fill_mask
from nlp_core.nsp        import next_sentence
from nlp_core.vision     import analyze_image
from nlp_core.generator  import generate_alert
from nlp_core.spoilage   import score

__all__ = [
    "sentiment", "classify", "ner", "match", "rank",
    "fill_mask", "next_sentence", "analyze_image", "generate_alert", "score",
]
__version__ = "3.0.0"
