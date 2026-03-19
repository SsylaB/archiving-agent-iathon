"""
EDF Archive Agent — Tools
IBM IA-THON with EDF

Toutes les fonctions exposées à watsonx Orchestrate via le décorateur @tool.
"""

import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

OLLAMA_MODEL = "llama3"
OLLAMA_URL   = "http://localhost:11434/api/generate"

try:
    from ibm_watsonx_orchestrate.agent_builder.tools import tool
except ImportError:
    def tool(fn):
        return fn

# ---------------------------------------------------------------------------
# Taxonomy (inline — pas de dépendance externe)
# ---------------------------------------------------------------------------

TAXONOMY = [
    {"typologie": "Note",         "typologie_detaillee": "Note gouvernance",              "delai_conservation": "20 ans",      "keywords": ["gouvernance","note","décision","comité","direction","stratégie","politique","règlement","charte","délibération"]},
    {"typologie": "Présentation", "typologie_detaillee": "Présentation solution",          "delai_conservation": "10 ans",      "keywords": ["solution","architecture","technique","système","plateforme","déploiement","infrastructure","intégration","POC","prototype"]},
    {"typologie": "Présentation", "typologie_detaillee": "Présentation métier",            "delai_conservation": "5 ans",       "keywords": ["métier","processus","activité","département","service","équipe","organisation","workflow","procédure","opérationnel"]},
    {"typologie": "Présentation", "typologie_detaillee": "Offre de service",               "delai_conservation": "20 ans",      "keywords": ["offre","service","prestation","catalogue","tarif","contrat","proposition commerciale","devis","forfait","SLA"]},
    {"typologie": "Présentation", "typologie_detaillee": "Organigramme",                   "delai_conservation": "20 ans",      "keywords": ["organigramme","hiérarchie","structure","organisation","responsable","manager","directeur","N+1","périmètre managérial"]},
    {"typologie": "Présentation", "typologie_detaillee": "Rôles des acteurs",              "delai_conservation": "20 ans",      "keywords": ["rôle","acteur","responsabilité","RACI","mission","profil","fiche de poste","périmètre","compétence","attributions"]},
    {"typologie": "Présentation", "typologie_detaillee": "Contexte",                       "delai_conservation": "20 ans",      "keywords": ["contexte","enjeux","environnement","marché","réglementation","objectifs","vision","cadrage","périmètre projet"]},
    {"typologie": "Parcours",     "typologie_detaillee": "Parcours formation",             "delai_conservation": "10 ans",      "keywords": ["formation","parcours","apprentissage","module","e-learning","session","apprenant","formateur","compétence","certification","programme","pédagogie","tutorat"]},
    {"typologie": "Parcours",     "typologie_detaillee": "Fiche cas d'usage",              "delai_conservation": "20 ans",      "keywords": ["cas d'usage","use case","scénario","utilisateur","besoin","fonctionnalité","user story","acceptance","épic"]},
    {"typologie": "Parcours",     "typologie_detaillee": "Guide utilisateur",              "delai_conservation": "20 ans",      "keywords": ["guide","utilisateur","manuel","tutoriel","mode d'emploi","pas à pas","procédure","aide","FAQ","documentation utilisateur"]},
    {"typologie": "Parcours",     "typologie_detaillee": "Communication",                  "delai_conservation": "50 ans",      "keywords": ["communication","message","campagne","diffusion","annonce","newsletter","communiqué","affichage","sensibilisation"]},
    {"typologie": "Support",      "typologie_detaillee": "Support comité",                 "delai_conservation": "élimination", "keywords": ["comité","réunion","ordre du jour","compte-rendu","CR","PV","procès-verbal","séance","délibération comité"]},
    {"typologie": "Support",      "typologie_detaillee": "Support atelier",                "delai_conservation": "20 ans",      "keywords": ["atelier","workshop","brainstorming","facilitation","post-it","miro","retro","sprint","kanban","whiteboard"]},
    {"typologie": "Besoin",       "typologie_detaillee": "Définition du besoin",           "delai_conservation": "10 ans",      "keywords": ["besoin","expression","recueil","exigence","spécification","cahier des charges","périmètre fonctionnel","attendu","objectif projet"]},
    {"typologie": "Besoin",       "typologie_detaillee": "Atelier",                        "delai_conservation": "10 ans",      "keywords": ["atelier besoin","co-construction","idéation","design thinking","recueil besoin","interview","questionnaire","enquête"]},
    {"typologie": "Besoin",       "typologie_detaillee": "Description solution technique", "delai_conservation": "20 ans",      "keywords": ["description technique","spécification technique","DAT","dossier architecture","API","base de données","microservice","cloud","sécurité"]},
    {"typologie": "Besoin",       "typologie_detaillee": "Estimation gains",               "delai_conservation": "20 ans",      "keywords": ["gains","estimation","ROI","bénéfices","valeur","économies","chiffrage","business case","rentabilité","impact"]},
    {"typologie": "Solution",     "typologie_detaillee": "Proposition cadrage",            "delai_conservation": "20 ans",      "keywords": ["cadrage","proposition","avant-projet","faisabilité","étude","note de cadrage","lancement","kick-off","initialisation"]},
    {"typologie": "Solution",     "typologie_detaillee": "Tests",                          "delai_conservation": "20 ans",      "keywords": ["test","recette","validation","UAT","qualification","jeu de test","scénario test","bug","anomalie","correctif"]},
    {"typologie": "Solution",     "typologie_detaillee": "REX POC",                        "delai_conservation": "20 ans",      "keywords": ["REX","retour d'expérience","POC","proof of concept","bilan","enseignements","capitalisation","lessons learned","expérimentation"]},
]

FILENAME_HINTS = {
    r"organi":                   ("Présentation", "Organigramme"),
    r"offre.?service|catalogue": ("Présentation", "Offre de service"),
    r"role|rôle|raci":           ("Présentation", "Rôles des acteurs"),
    r"contexte":                 ("Présentation", "Contexte"),
    r"formation|parcours.?form": ("Parcours",     "Parcours formation"),
    r"use.?case|cas.?usage":     ("Parcours",     "Fiche cas d'usage"),
    r"guide.?util|manuel":       ("Parcours",     "Guide utilisateur"),
    r"communic":                 ("Parcours",     "Communication"),
    r"comite|comité":            ("Support",      "Support comité"),
    r"atelier|workshop":         ("Support",      "Support atelier"),
    r"besoin":                   ("Besoin",       "Définition du besoin"),
    r"architecture|dat\b":       ("Besoin",       "Description solution technique"),
    r"gains|roi|business.?case": ("Besoin",       "Estimation gains"),
    r"cadrage|kick.?off":        ("Solution",     "Proposition cadrage"),
    r"test|recette|uat":         ("Solution",     "Tests"),
    r"rex|poc":                  ("Solution",     "REX POC"),
    r"gouvernance|note":         ("Note",         "Note gouvernance"),
    r"solution":                 ("Présentation", "Présentation solution"),
    r"metier|métier":            ("Présentation", "Présentation métier"),
}

STOPWORDS = {
    "le","la","les","de","du","des","un","une","en","et","ou","à","au","aux",
    "dans","sur","par","pour","avec","ce","qui","que","qu","il","elle","ils",
    "elles","nous","vous","on","se","si","ne","pas","plus","est","sont","a",
    "ont","être","avoir","this","that","the","and","or","of","in","to","for",
    "is","are","was","were","be","has","have","had","it","its","we","you",
    "he","she","they","leur","leurs","mon","ma","mes","son","sa","ses",
    "notre","votre","tout","tous","toute","toutes","très","bien","aussi",
    "comme","mais","donc","car","lors","entre","cette","cet","ces",
}

def _llm(prompt: str, retries: int = 3) -> str:
    """Appelle Ollama avec retry. Retourne le texte généré, ou '' après échec."""
    import urllib.request
    for attempt in range(retries):
        try:
            body = json.dumps({"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}).encode()
            req  = urllib.request.Request(OLLAMA_URL, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read())["response"].strip()
        except Exception:
            if attempt == retries - 1:
                return ""


RETENTION_COLORS = {
    "élimination": "FCE4D6",
    "5 ans":       "FFF2CC",
    "10 ans":      "FFF2CC",
    "20 ans":      "E2EFDA",
    "50 ans":      "D5E8D4",
}


# ---------------------------------------------------------------------------
# Internal helpers (not exposed as tools)
# ---------------------------------------------------------------------------

def _read_txt(path: Path) -> str:
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_bytes().decode("utf-8", errors="replace")


def _read_docx(path: Path) -> str:
    from docx import Document
    doc = Document(str(path))
    parts = []
    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text.strip())
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(c.text.strip() for c in row.cells if c.text.strip())
            if row_text:
                parts.append(row_text)
    return "\n".join(parts)


def _read_pptx(path: Path) -> str:
    from pptx import Presentation
    prs = Presentation(str(path))
    parts = []
    for i, slide in enumerate(prs.slides, 1):
        slide_parts = [
            shape.text.strip()
            for shape in slide.shapes
            if hasattr(shape, "text") and shape.text.strip()
        ]
        if slide_parts:
            parts.append(f"[Slide {i}] " + " | ".join(slide_parts))
    return "\n".join(parts)


def _read_pdf(path: Path) -> str:
    import pdfplumber
    pages = []
    with pdfplumber.open(str(path)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text and text.strip():
                pages.append(text.strip())
    return "\n\n".join(pages)


def _keyword_classify(file_name: str, text: str) -> dict:
    normalized = text.lower()
    scores = []
    for entry in TAXONOMY:
        hits = sum(1 for kw in entry["keywords"] if kw.lower() in normalized)
        scores.append({**entry, "_score": hits})
    scores.sort(key=lambda x: x["_score"], reverse=True)
    best = scores[0]
    total = sum(s["_score"] for s in scores)
    confidence = round(min((best["_score"] / max(total, 1)) * 4, 1.0), 3)

    # Filename fallback when confidence is low
    if confidence < 0.15:
        name = file_name.lower()
        for pattern, (typo, detail) in FILENAME_HINTS.items():
            if re.search(pattern, name):
                entry = next((e for e in TAXONOMY if e["typologie"] == typo and e["typologie_detaillee"] == detail), best)
                return {**entry, "methode": "filename_hint", "confidence": 0.4}

    return {**best, "methode": "keywords", "confidence": confidence}


def _extract_keywords(text: str, top_n: int = 8) -> list:
    words = re.findall(r"[a-zA-ZàâäéèêëîïôùûüçÀÂÄÉÈÊËÎÏÔÙÛÜÇ]{4,}", text.lower())
    filtered = [w for w in words if w not in STOPWORDS]
    return [w for w, _ in Counter(filtered).most_common(top_n)]


def _build_summary(text: str, max_len: int = 400) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if len(s.strip()) > 30]
    if not sentences:
        return (cleaned[:max_len] + "...") if len(cleaned) > max_len else cleaned
    keywords = set(_extract_keywords(cleaned, 15))
    scored = sorted(
        enumerate(sentences),
        key=lambda x: len(set(re.findall(r"\w{4,}", x[1].lower())) & keywords) - x[0] * 0.05,
        reverse=True,
    )
    top = sorted(scored[:3], key=lambda x: x[0])
    summary = " ".join(s for _, s in top)
    return (summary[:max_len].rsplit(" ", 1)[0] + "...") if len(summary) > max_len else summary


def _thin_border():
    from openpyxl.styles import Border, Side
    s = Side(border_style="thin", color="BDD7EE")
    return Border(left=s, right=s, top=s, bottom=s)


def _fill(hex_color: str):
    from openpyxl.styles import PatternFill
    return PatternFill("solid", start_color=hex_color, fgColor=hex_color)


def _hfont(size=11):
    from openpyxl.styles import Font
    return Font(name="Arial", size=size, bold=True, color="FFFFFF")


def _cfont(bold=False):
    from openpyxl.styles import Font
    return Font(name="Arial", size=10, bold=bold)


# ---------------------------------------------------------------------------
# Tool 0 — list_documents
# ---------------------------------------------------------------------------

@tool
def list_documents(folder_path: str) -> dict:
    """
    Liste tous les documents supportés (PDF, DOCX, PPTX, TXT) dans un dossier.

    Args:
        folder_path: Chemin absolu ou relatif vers le dossier à scanner.

    Returns:
        Dictionnaire contenant : folder, files (liste de chemins absolus), count, error.
    """
    SUPPORTED = {".pdf", ".docx", ".pptx", ".txt"}
    path = Path(folder_path).resolve()

    if not path.exists():
        return {"folder": str(path), "files": [], "count": 0, "error": f"Dossier introuvable : {path}"}
    if not path.is_dir():
        return {"folder": str(path), "files": [], "count": 0, "error": f"N'est pas un dossier : {path}"}

    files = sorted(str(f) for f in path.iterdir() if f.is_file() and f.suffix.lower() in SUPPORTED)
    return {"folder": str(path), "files": files, "count": len(files), "error": None}


# ---------------------------------------------------------------------------
# Tool 1 — read_document
# ---------------------------------------------------------------------------

@tool
def read_document(file_path: str) -> dict:
    """
    Extrait le contenu textuel d'un document archivistique EDF.
    Supporte les formats PDF, DOCX, PPTX et TXT.

    Args:
        file_path: Chemin absolu ou relatif vers le fichier à lire.

    Returns:
        Dictionnaire contenant : file_name, file_type, text (contenu extrait), error (None si succès).
    """
    path = Path(file_path).resolve()
    suffix = path.suffix.lower()
    result = {"file_name": path.name, "file_path": str(path), "file_type": suffix, "text": "", "error": None}

    if not path.exists():
        result["error"] = f"Fichier introuvable : {path}"
        return result

    readers = {".txt": _read_txt, ".docx": _read_docx, ".pptx": _read_pptx, ".pdf": _read_pdf}
    reader = readers.get(suffix)
    if reader is None:
        result["error"] = f"Format non supporté : {suffix}"
        return result

    try:
        result["text"] = reader(path)
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"

    return result


# ---------------------------------------------------------------------------
# Tool 2 — classify_document
# ---------------------------------------------------------------------------

@tool
def classify_document(file_name: str, text: str) -> dict:
    """
    Classifie un document selon la taxonomie archivistique EDF.
    Retourne la typologie principale, la typologie détaillée et le délai de conservation.

    Args:
        file_name: Nom du fichier (utilisé pour les heuristiques de nom).
        text: Contenu textuel extrait du document.

    Returns:
        Dictionnaire contenant : typologie, typologie_detaillee, delai_conservation, methode, confidence.
    """
    if not text or len(text.strip()) < 10:
        name = file_name.lower()
        for pattern, (typo, detail) in FILENAME_HINTS.items():
            if re.search(pattern, name):
                entry = next((e for e in TAXONOMY if e["typologie"] == typo and e["typologie_detaillee"] == detail), TAXONOMY[0])
                return {"typologie": entry["typologie"], "typologie_detaillee": entry["typologie_detaillee"],
                        "delai_conservation": entry["delai_conservation"], "methode": "filename_hint", "confidence": 0.5}
        return {"typologie": "Note", "typologie_detaillee": "Note gouvernance",
                "delai_conservation": "20 ans", "methode": "fallback", "confidence": 0.0}

    # ── Tentative LLM ────────────────────────────────────────────────────
    taxonomy_str = "\n".join(
        f"- typologie: \"{e['typologie']}\", typologie_detaillee: \"{e['typologie_detaillee']}\", delai_conservation: \"{e['delai_conservation']}\""
        for e in TAXONOMY
    )
    prompt = f"""Tu es un expert en archivistique pour EDF. Classifie le document ci-dessous selon la taxonomie EDF.

TAXONOMIE DISPONIBLE (choisir UNE entrée exactement) :
{taxonomy_str}

NOM DU FICHIER : {file_name}

EXTRAIT DU DOCUMENT (500 premiers caractères) :
{text[:500]}

Réponds UNIQUEMENT avec un objet JSON valide (sans markdown, sans explication) :
{{"typologie": "...", "typologie_detaillee": "...", "delai_conservation": "...", "confidence": 0.0}}

La confidence est un nombre entre 0.0 et 1.0 selon ta certitude."""

    llm_response = _llm(prompt)
    print(f"[LLM classify raw] {llm_response[:200]}")
    try:
        match = re.search(r"\{.*?\}", llm_response, re.DOTALL)
        if match:
            data = json.loads(match.group())
            llm_typo   = (data.get("typologie") or "").strip().lower()
            llm_detail = (data.get("typologie_detaillee") or "").strip().lower()
            # Match exact, puis fallback sur typologie_detaillee seule
            valid = next((e for e in TAXONOMY
                          if e["typologie"].lower() == llm_typo
                          and e["typologie_detaillee"].lower() == llm_detail), None)
            if not valid:
                valid = next((e for e in TAXONOMY
                              if e["typologie_detaillee"].lower() == llm_detail), None)
            if valid:
                return {
                    "typologie":           valid["typologie"],
                    "typologie_detaillee": valid["typologie_detaillee"],
                    "delai_conservation":  valid["delai_conservation"],
                    "methode":             "llm",
                    "confidence":          float(data.get("confidence", 0.8)),
                }
            print(f"[LLM classify] Valeur inconnue: '{data.get('typologie')}' / '{data.get('typologie_detaillee')}'")
    except (json.JSONDecodeError, ValueError, KeyError) as e:
        print(f"[LLM classify] Parse error: {e}")

    return {"typologie": None, "typologie_detaillee": None, "delai_conservation": None,
            "methode": "llm_error", "confidence": 0.0}


# ---------------------------------------------------------------------------
# Tool 3 — summarize_document
# ---------------------------------------------------------------------------

@tool
def summarize_document(text: str) -> dict:
    """
    Génère un résumé court et une liste de mots-clés à partir du contenu textuel d'un document.

    Args:
        text: Contenu textuel du document.

    Returns:
        Dictionnaire contenant : summary (résumé), keywords (liste de mots-clés), char_count, word_count.
    """
    if not text or len(text.strip()) < 10:
        return {"summary": "Document vide ou illisible.", "keywords": [], "char_count": 0, "word_count": 0}

    # ── Tentative LLM ────────────────────────────────────────────────────
    prompt = f"""Tu es un expert en archivistique pour EDF. Analyse ce document et génère :
1. Un résumé clair et concis en français (2-3 phrases max, 200 caractères max)
2. Une liste de 8 mots-clés pertinents en français

EXTRAIT DU DOCUMENT (1000 premiers caractères) :
{text[:1000]}

Réponds UNIQUEMENT avec un objet JSON valide (sans markdown, sans explication) :
{{"summary": "...", "keywords": ["mot1", "mot2", "mot3", "mot4", "mot5", "mot6", "mot7", "mot8"]}}"""

    llm_response = _llm(prompt)
    try:
        match = re.search(r"\{[^{}]+\}", llm_response, re.DOTALL)
        if match:
            data = json.loads(match.group())
            if data.get("summary") and data.get("keywords"):
                return {
                    "summary":    data["summary"],
                    "keywords":   data["keywords"][:8],
                    "char_count": len(text),
                    "word_count": len(re.findall(r"\w+", text)),
                }
    except (json.JSONDecodeError, ValueError, KeyError):
        pass

    return {"summary": "Erreur LLM.", "keywords": [], "char_count": len(text), "word_count": len(re.findall(r"\w+", text))}


# ---------------------------------------------------------------------------
# Tool 4 — generate_report
# ---------------------------------------------------------------------------

@tool
def generate_report(results_json: str, output_path: str) -> dict:
    """
    Génère un rapport Excel formaté à partir des résultats de classification.

    Args:
        results_json: Chaîne JSON représentant une liste de résultats de classification.
                      Chaque élément doit contenir : file_name, file_type, typologie,
                      typologie_detaillee, delai_conservation, methode, confidence,
                      summary, keywords, char_count, word_count, error.
        output_path: Chemin du fichier Excel à créer (ex: output/rapport.xlsx).

    Returns:
        Dictionnaire contenant : output_path, total_files, classified, errors.
    """
    import json as _json
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter

    results = _json.loads(results_json)

    wb = Workbook()

    # ── Sheet 1: Classification ──────────────────────────────────────────
    ws = wb.active
    ws.title = "Rapport de classification"

    ws.merge_cells("A1:J1")
    ws["A1"].value = "EDF — Rapport de Classification Archivistique"
    ws["A1"].font = Font(name="Arial", size=14, bold=True, color="FFFFFF")
    ws["A1"].fill = _fill("1F3864")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    ws.merge_cells("A2:J2")
    ws["A2"].value = f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}  •  {len(results)} fichier(s) traité(s)"
    ws["A2"].font = Font(name="Arial", size=9, italic=True, color="888888")
    ws["A2"].fill = _fill("EAF0FB")
    ws["A2"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[2].height = 16

    ws.append([])  # row 3

    headers = ["Fichier","Type","Typologie","Typologie détaillée","Délai de conservation","Méthode","Confiance","Résumé","Mots-clés","Statut"]
    ws.append(headers)
    for ci, _ in enumerate(headers, 1):
        c = ws.cell(row=4, column=ci)
        c.font = _hfont()
        c.fill = _fill("2E75B6")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = _thin_border()
    ws.row_dimensions[4].height = 22
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = "A4:J4"

    for i, r in enumerate(results):
        rn = 5 + i
        kw = ", ".join(r.get("keywords") or [])
        conf = f"{round((r.get('confidence') or 0) * 100)}%"
        delai = r.get("delai_conservation") or "—"
        status = "✓ Classé" if not r.get("error") else f"⚠ {r['error']}"
        row_data = [
            r.get("file_name",""), (r.get("file_type","")).lstrip(".").upper(),
            r.get("typologie",""), r.get("typologie_detaillee",""),
            delai, r.get("methode",""), conf,
            r.get("summary",""), kw, status,
        ]
        ws.append(row_data)
        bg = RETENTION_COLORS.get(delai.lower(), "F2F7FB" if i % 2 == 0 else "FFFFFF")
        for ci, _ in enumerate(row_data, 1):
            c = ws.cell(row=rn, column=ci)
            c.font = _cfont(bold=(ci == 5))
            c.border = _thin_border()
            c.alignment = Alignment(vertical="top", wrap_text=(ci in (8, 9)),
                                    horizontal="center" if ci == 7 else "left")
            c.fill = _fill(bg if ci == 5 else ("F2F7FB" if i % 2 == 0 else "FFFFFF"))
        ws.row_dimensions[rn].height = 50

    for ci, w in enumerate([32,7,16,26,20,14,11,55,40,18], 1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    # ── Sheet 2: Synthèse ────────────────────────────────────────────────
    ws2 = wb.create_sheet("Synthèse")
    ws2.merge_cells("A1:D1")
    ws2["A1"].value = "Synthèse par Typologie"
    ws2["A1"].font = _hfont(13)
    ws2["A1"].fill = _fill("1F3864")
    ws2["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[1].height = 26
    ws2.append([])
    for ci, h in enumerate(["Typologie","Délai de conservation","Nombre de documents","Confiance moyenne"], 1):
        c = ws2.cell(row=3, column=ci)
        c.value = h
        c.font = _hfont()
        c.fill = _fill("2E75B6")
        c.alignment = Alignment(horizontal="center")
        c.border = _thin_border()
    ws2.row_dimensions[3].height = 20

    agg = defaultdict(lambda: {"count": 0, "conf_sum": 0.0, "delai": ""})
    for r in results:
        if not r.get("error"):
            key = r.get("typologie_detaillee") or "Non classifié"
            agg[key]["count"] += 1
            agg[key]["conf_sum"] += r.get("confidence") or 0
            agg[key]["delai"] = r.get("delai_conservation") or "—"
    for i, (detail, data) in enumerate(sorted(agg.items(), key=lambda x: x[0] or "")):
        rn = 4 + i
        avg = f"{round(data['conf_sum'] / data['count'] * 100)}%" if data["count"] else "0%"
        for ci, val in enumerate([detail, data["delai"], data["count"], avg], 1):
            c = ws2.cell(row=rn, column=ci)
            c.value = val
            c.font = _cfont()
            c.border = _thin_border()
            c.alignment = Alignment(horizontal="left" if ci <= 2 else "center")
            c.fill = _fill("F2F7FB" if i % 2 == 0 else "FFFFFF")
    for col, w in zip("ABCD", [30, 22, 22, 18]):
        ws2.column_dimensions[col].width = w

    # ── Sheet 3: Référentiel ─────────────────────────────────────────────
    ws3 = wb.create_sheet("Référentiel taxonomie")
    ws3.merge_cells("A1:D1")
    ws3["A1"].value = "Référentiel de Classification EDF"
    ws3["A1"].font = _hfont(13)
    ws3["A1"].fill = _fill("1F3864")
    ws3["A1"].alignment = Alignment(horizontal="center")
    ws3.row_dimensions[1].height = 26
    ws3.append([])
    for ci, h in enumerate(["Typologie","Typologie détaillée","Délai de conservation","Mots-clés principaux"], 1):
        c = ws3.cell(row=3, column=ci)
        c.value = h
        c.font = _hfont()
        c.fill = _fill("2E75B6")
        c.alignment = Alignment(horizontal="center")
        c.border = _thin_border()
    ws3.row_dimensions[3].height = 20
    for i, entry in enumerate(TAXONOMY):
        rn = 4 + i
        for ci, val in enumerate([entry["typologie"], entry["typologie_detaillee"], entry["delai_conservation"], ", ".join(entry["keywords"][:8])], 1):
            c = ws3.cell(row=rn, column=ci)
            c.value = val
            c.font = _cfont(bold=(ci == 3))
            c.border = _thin_border()
            c.alignment = Alignment(horizontal="left", wrap_text=(ci == 4))
            c.fill = _fill(RETENTION_COLORS.get(entry["delai_conservation"].lower(), "F2F7FB") if ci == 3 else ("F2F7FB" if i % 2 == 0 else "FFFFFF"))
        ws3.row_dimensions[rn].height = 18
    for col, w in zip("ABCD", [20, 28, 20, 60]):
        ws3.column_dimensions[col].width = w

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)

    classified = sum(1 for r in results if not r.get("error"))
    return {"output_path": str(output_path), "total_files": len(results),
            "classified": classified, "errors": len(results) - classified}
