"""
tool: classify_document
Classifies a document against the EDF archival taxonomy.

Strategy:
  1. Keyword scoring (fast, deterministic) → primary classification
  2. LLM re-ranking via IBM watsonx (if available) → can override
  3. Returns top match with confidence score
"""

import re
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from knowledge.taxonomy import TAXONOMY


# ---------------------------------------------------------------------------
# Keyword-based scorer
# ---------------------------------------------------------------------------

def _normalize(text: str) -> str:
    return text.lower()


def _keyword_scores(text: str) -> list[dict]:
    normalized = _normalize(text)
    scores = []
    for entry in TAXONOMY:
        hits = sum(1 for kw in entry["keywords"] if kw.lower() in normalized)
        scores.append({**entry, "_score": hits})
    scores.sort(key=lambda x: x["_score"], reverse=True)
    return scores


def _pick_best_keyword(text: str) -> tuple[dict, float]:
    scores = _keyword_scores(text)
    best = scores[0]
    total_hits = sum(s["_score"] for s in scores)
    confidence = round(best["_score"] / max(total_hits, 1), 3)
    return best, confidence


# ---------------------------------------------------------------------------
# Filename heuristics
# ---------------------------------------------------------------------------

FILENAME_HINTS = {
    r"organi": ("Présentation", "Organigramme"),
    r"offre.?service|catalogue": ("Présentation", "Offre de service"),
    r"rôle|role|raci": ("Présentation", "Rôles des acteurs"),
    r"contexte": ("Présentation", "Contexte"),
    r"formation|parcours.?form|apprenant": ("Parcours", "Parcours formation"),
    r"use.?case|cas.?usage": ("Parcours", "Fiche cas d'usage"),
    r"guide.?util|manuel": ("Parcours", "Guide utilisateur"),
    r"communic": ("Parcours", "Communication"),
    r"comité|cr.?comit": ("Support", "Support comité"),
    r"atelier|workshop": ("Support", "Support atelier"),
    r"besoin|expression.?besoin": ("Besoin", "Définition du besoin"),
    r"architecture|dat|dossier.?tech": ("Besoin", "Description solution technique"),
    r"gains|roi|business.?case": ("Besoin", "Estimation gains"),
    r"cadrage|kick.?off": ("Solution", "Proposition cadrage"),
    r"test|recette|uat": ("Solution", "Tests"),
    r"rex|retour.?exp|poc": ("Solution", "REX POC"),
    r"gouvernance|note": ("Note", "Note gouvernance"),
    r"solution|archi": ("Présentation", "Présentation solution"),
    r"metier|métier": ("Présentation", "Présentation métier"),
}


def _filename_hint(filename: str) -> Optional[tuple[str, str]]:
    name = filename.lower()
    for pattern, result in FILENAME_HINTS.items():
        if re.search(pattern, name):
            return result
    return None


# ---------------------------------------------------------------------------
# Public tool function
# ---------------------------------------------------------------------------

def classify_document(file_name: str, text: str) -> dict:
    """
    Classifies a document according to the EDF archival taxonomy.

    Args:
        file_name: Name of the file (used for filename heuristics).
        text: Extracted text content of the document.

    Returns:
        dict with keys:
          - typologie (str)
          - typologie_detaillee (str)
          - delai_conservation (str)
          - methode (str): "keywords" | "filename_hint" | "fallback"
          - confidence (float): 0–1 score
    """
    # --- Guard: empty text ---
    if not text or len(text.strip()) < 10:
        hint = _filename_hint(file_name)
        if hint:
            entry = next(
                (e for e in TAXONOMY if e["typologie"] == hint[0] and e["typologie_detaillee"] == hint[1]),
                TAXONOMY[0]
            )
            return {
                "typologie": entry["typologie"],
                "typologie_detaillee": entry["typologie_detaillee"],
                "delai_conservation": entry["delai_conservation"],
                "methode": "filename_hint",
                "confidence": 0.5,
            }
        return {
            "typologie": "Note",
            "typologie_detaillee": "Note gouvernance",
            "delai_conservation": "20 ans",
            "methode": "fallback",
            "confidence": 0.0,
        }

    # --- Keyword scoring on text ---
    best, confidence = _pick_best_keyword(text)

    # --- Filename hint can reinforce or override low-confidence result ---
    if confidence < 0.15:
        hint = _filename_hint(file_name)
        if hint:
            entry = next(
                (e for e in TAXONOMY if e["typologie"] == hint[0] and e["typologie_detaillee"] == hint[1]),
                best
            )
            return {
                "typologie": entry["typologie"],
                "typologie_detaillee": entry["typologie_detaillee"],
                "delai_conservation": entry["delai_conservation"],
                "methode": "filename_hint",
                "confidence": 0.4,
            }

    return {
        "typologie": best["typologie"],
        "typologie_detaillee": best["typologie_detaillee"],
        "delai_conservation": best["delai_conservation"],
        "methode": "keywords",
        "confidence": min(confidence * 4, 1.0),  # scale to 0–1
    }


if __name__ == "__main__":
    import json
    sample = "Ce document présente le parcours de formation EDF pour les agents 2025."
    print(json.dumps(classify_document("parcours_formation.pdf", sample), ensure_ascii=False, indent=2))
