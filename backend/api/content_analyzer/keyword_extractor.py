from keybert import KeyBERT
from sentence_transformers import SentenceTransformer

# MiniLM lightweight model
_model = SentenceTransformer("all-MiniLM-L6-v2")
_kw_model = KeyBERT(model=_model)

def extract_keywords_keybert(text: str, top_k: int = 10):
    """
    Safe universal KeyBERT extraction that works with all versions.
    """

    if not text or len(text.strip()) == 0:
        return []

    try:
        # Modern KeyBERT API (works in version 0.9.0)
        keywords = _kw_model.extract_keywords(
            text,
            keyphrase_ngram_range=(1, 3),
            stop_words='english',
            top_k=top_k
        )

    except TypeError:
        # Fallback for legacy API
        keywords = _kw_model.extract_keywords(
            text,
            keyphrase_ngram_range=(1, 3)
        )
        keywords = keywords[:top_k]

    return [kw[0] for kw in keywords]
