"""
tool: summarize_document
Generates a short summary and keyword list from document text.
Uses heuristic extraction (no external LLM dependency).
"""

import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


# Stopwords (French + English)
STOPWORDS = {
    "le", "la", "les", "de", "du", "des", "un", "une", "en", "et", "ou", "à",
    "au", "aux", "dans", "sur", "par", "pour", "avec", "ce", "qui", "que", "qu",
    "il", "elle", "ils", "elles", "nous", "vous", "on", "se", "si", "ne", "pas",
    "plus", "est", "sont", "a", "ont", "être", "avoir", "this", "that", "the",
    "and", "or", "of", "in", "to", "for", "is", "are", "was", "were", "be",
    "has", "have", "had", "it", "its", "we", "you", "he", "she", "they",
    "leur", "leurs", "mon", "ma", "mes", "son", "sa", "ses", "notre", "votre",
    "tout", "tous", "toute", "toutes", "très", "bien", "aussi", "comme",
    "mais", "donc", "car", "lors", "lors", "entre", "cette", "cet", "ces",
}


def _clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s\-àâäéèêëîïôùûüç.,!?]", " ", text, flags=re.UNICODE)
    return text.strip()


def _sentences(text: str) -> list[str]:
    raw = re.split(r"(?<=[.!?])\s+", text)
    return [s.strip() for s in raw if len(s.strip()) > 30]


def _extract_keywords(text: str, top_n: int = 8) -> list[str]:
    words = re.findall(r"[a-zA-ZàâäéèêëîïôùûüçÀÂÄÉÈÊËÎÏÔÙÛÜÇ]{4,}", text.lower())
    filtered = [w for w in words if w not in STOPWORDS]
    counts = Counter(filtered)
    return [word for word, _ in counts.most_common(top_n)]


def _build_summary(text: str, max_sentences: int = 3) -> str:
    cleaned = _clean(text)
    sentences = _sentences(cleaned)
    if not sentences:
        first_500 = cleaned[:500].strip()
        return first_500 + ("..." if len(cleaned) > 500 else "")
    # Score sentences by keyword density
    keywords = set(_extract_keywords(cleaned, top_n=15))
    scored = []
    for i, sent in enumerate(sentences):
        words = set(re.findall(r"\w{4,}", sent.lower()))
        score = len(words & keywords) - (i * 0.05)  # slight penalty for later sentences
        scored.append((score, sent))
    scored.sort(reverse=True)
    top = [s for _, s in scored[:max_sentences]]
    # Re-sort by original order
    order = {s: i for i, s in enumerate(sentences)}
    top.sort(key=lambda s: order.get(s, 999))
    return " ".join(top)


def summarize_document(text: str, max_summary_length: int = 400) -> dict:
    """
    Generates a summary and keyword list from document text.

    Args:
        text: Extracted text of the document.
        max_summary_length: Max characters for the summary.

    Returns:
        dict with keys:
          - summary (str): Short human-readable summary
          - keywords (list[str]): Top extracted keywords
          - char_count (int): Original text length
          - word_count (int): Approximate word count
    """
    if not text or len(text.strip()) < 10:
        return {
            "summary": "Document vide ou illisible.",
            "keywords": [],
            "char_count": 0,
            "word_count": 0,
        }

    summary = _build_summary(text)
    if len(summary) > max_summary_length:
        summary = summary[:max_summary_length].rsplit(" ", 1)[0] + "..."

    keywords = _extract_keywords(text, top_n=8)
    words = re.findall(r"\w+", text)

    return {
        "summary": summary,
        "keywords": keywords,
        "char_count": len(text),
        "word_count": len(words),
    }


if __name__ == "__main__":
    import json, sys
    sample = open(sys.argv[1]).read() if len(sys.argv) > 1 else "Parcours de formation EDF 2025. Ce document présente les modules de formation disponibles pour les agents."
    print(json.dumps(summarize_document(sample), ensure_ascii=False, indent=2))
