"""Génère la présentation PowerPoint du projet EDF Archive Agent."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

# ── Palette EDF ──────────────────────────────────────────────────────────────
BLEU_EDF    = RGBColor(0x00, 0x47, 0x9D)   # bleu EDF
BLEU_FONCE  = RGBColor(0x1F, 0x38, 0x64)   # bleu nuit
ORANGE      = RGBColor(0xFF, 0x6B, 0x00)   # accent orange
BLANC       = RGBColor(0xFF, 0xFF, 0xFF)
GRIS_CLAIR  = RGBColor(0xF2, 0xF7, 0xFB)
GRIS_TEXTE  = RGBColor(0x44, 0x44, 0x44)

W = Inches(13.33)
H = Inches(7.5)


def new_prs():
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H
    return prs


def blank_slide(prs):
    blank = prs.slide_layouts[6]  # totalement vide
    return prs.slides.add_slide(blank)


def bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def box(slide, x, y, w, h, color: RGBColor, alpha=None):
    shape = slide.shapes.add_shape(1, x, y, w, h)  # MSO_SHAPE_TYPE.RECTANGLE
    shape.line.fill.background()
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    return shape


def txt(slide, text, x, y, w, h, size=24, bold=False, color=BLANC,
        align=PP_ALIGN.LEFT, wrap=True, italic=False):
    tf_box = slide.shapes.add_textbox(x, y, w, h)
    tf = tf_box.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tf_box


def bullet_slide(prs, title_text, bullets, accent=ORANGE):
    slide = blank_slide(prs)
    bg(slide, BLANC)

    # Barre gauche colorée
    box(slide, 0, 0, Inches(0.18), H, BLEU_EDF)

    # Header band
    box(slide, Inches(0.18), 0, W - Inches(0.18), Inches(1.4), BLEU_FONCE)

    txt(slide, title_text,
        Inches(0.5), Inches(0.2), W - Inches(1), Inches(1.1),
        size=32, bold=True, color=BLANC, align=PP_ALIGN.LEFT)

    # Accent line under header
    box(slide, Inches(0.18), Inches(1.4), W - Inches(0.18), Inches(0.06), accent)

    y = Inches(1.7)
    for icon, line in bullets:
        box(slide, Inches(0.5), y + Inches(0.05), Inches(0.06), Inches(0.35), accent)
        txt(slide, f"  {icon}  {line}",
            Inches(0.65), y, W - Inches(1.2), Inches(0.55),
            size=20, color=GRIS_TEXTE, align=PP_ALIGN.LEFT)
        y += Inches(0.65)

    # Footer
    box(slide, 0, H - Inches(0.4), W, Inches(0.4), BLEU_EDF)
    txt(slide, "EDF Archive Agent  •  IBM IA-THON 2025",
        Inches(0.3), H - Inches(0.38), W - Inches(0.6), Inches(0.36),
        size=11, color=BLANC, align=PP_ALIGN.CENTER)
    return slide


# ─────────────────────────────────────────────────────────────────────────────
prs = new_prs()

# ── Slide 1 : Titre ───────────────────────────────────────────────────────────
s1 = blank_slide(prs)
bg(s1, BLEU_FONCE)
box(s1, 0, 0, Inches(0.35), H, ORANGE)
box(s1, Inches(0.35), Inches(3.0), W - Inches(0.35), Inches(0.08), ORANGE)

txt(s1, "EDF Archive Agent",
    Inches(0.7), Inches(1.2), W - Inches(1.4), Inches(1.4),
    size=54, bold=True, color=BLANC, align=PP_ALIGN.LEFT)

txt(s1, "Classification intelligente de documents d'archives",
    Inches(0.7), Inches(2.6), W - Inches(1.4), Inches(0.7),
    size=26, color=RGBColor(0xB0, 0xC8, 0xF0), align=PP_ALIGN.LEFT)

txt(s1, "IBM IA-THON  •  EDF  •  2025",
    Inches(0.7), Inches(3.3), W - Inches(1.4), Inches(0.6),
    size=18, italic=True, color=RGBColor(0x88, 0xAA, 0xDD), align=PP_ALIGN.LEFT)

# Bloc bas droit — stack techno
box(s1, W - Inches(4.2), H - Inches(2.8), Inches(3.8), Inches(2.3), RGBColor(0x16, 0x2B, 0x50))
txt(s1, "🤖 LLaMA 3  |  🐍 Python\n📊 IBM watsonx Orchestrate\n📁 PDF · DOCX · PPTX · TXT",
    W - Inches(4.1), H - Inches(2.75), Inches(3.6), Inches(2.1),
    size=16, color=RGBColor(0xB0, 0xC8, 0xF0), align=PP_ALIGN.LEFT)

box(s1, 0, H - Inches(0.4), W, Inches(0.4), RGBColor(0x00, 0x30, 0x70))
txt(s1, "EDF Archive Agent  •  IBM IA-THON 2025",
    Inches(0.3), H - Inches(0.38), W - Inches(0.6), Inches(0.36),
    size=11, color=RGBColor(0x88, 0xAA, 0xDD), align=PP_ALIGN.CENTER)


# ── Slide 2 : Problématique ───────────────────────────────────────────────────
bullet_slide(prs, "Le problème", [
    ("📂", "EDF produit des milliers de documents d'archives chaque année"),
    ("🕐", "La classification manuelle est longue, coûteuse et sujette à erreurs"),
    ("📋", "Une taxonomie officielle EDF existe mais est rarement appliquée"),
    ("⚠️",  "Des délais de conservation mal appliqués = risques légaux et réglementaires"),
    ("🎯", "Objectif : automatiser la classification et l'archivage des documents"),
])

# ── Slide 3 : Solution ────────────────────────────────────────────────────────
bullet_slide(prs, "Notre solution", [
    ("🤖", "Agent IA qui classifie automatiquement chaque document"),
    ("🧠", "LLaMA 3 (via Ollama) comprend le contenu sémantique du document"),
    ("📚", "Taxonomie EDF intégrée : 20 typologies avec délais de conservation"),
    ("📁", "Organisation automatique des fichiers dans les bons dossiers"),
    ("📊", "Rapport Excel complet : classification, résumés, mots-clés, synthèse"),
])

# ── Slide 4 : Architecture ────────────────────────────────────────────────────
s4 = bullet_slide(prs, "Architecture", [
    ("", ""),("", ""),("", ""),("", ""),
])

# Pipeline visuel
steps = [
    ("📄", "Document\nentrée"),
    ("📖", "read_\ndocument"),
    ("🧠", "classify_\ndocument"),
    ("✍️",  "summarize_\ndocument"),
    ("📊", "generate_\nreport"),
    ("📁", "Archivage\ndossiers"),
]
colors = [BLEU_EDF, BLEU_EDF, ORANGE, ORANGE, BLEU_EDF, BLEU_EDF]
xstart = Inches(0.5)
bw, bh = Inches(1.8), Inches(1.4)
by = Inches(2.5)
gap = Inches(0.22)

for i, ((icon, label), col) in enumerate(zip(steps, colors)):
    bx = xstart + i * (bw + gap)
    box(s4, bx, by, bw, bh, col)
    txt(s4, f"{icon}\n{label}", bx, by + Inches(0.1), bw, bh,
        size=14, bold=False, color=BLANC, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        txt(s4, "→", bx + bw, by + Inches(0.45), gap + Inches(0.05), Inches(0.5),
            size=18, bold=True, color=BLEU_EDF, align=PP_ALIGN.CENTER)

txt(s4, "IBM watsonx Orchestrate orchestre les tools  •  LLaMA 3 (Ollama) fait la classification et le résumé",
    Inches(0.5), Inches(4.2), W - Inches(1), Inches(0.6),
    size=15, italic=True, color=GRIS_TEXTE, align=PP_ALIGN.CENTER)


# ── Slide 5 : Taxonomie EDF ───────────────────────────────────────────────────
s5 = blank_slide(prs)
bg(s5, BLANC)
box(s5, 0, 0, Inches(0.18), H, BLEU_EDF)
box(s5, Inches(0.18), 0, W - Inches(0.18), Inches(1.4), BLEU_FONCE)
txt(s5, "Taxonomie EDF intégrée",
    Inches(0.5), Inches(0.2), W - Inches(1), Inches(1.1),
    size=32, bold=True, color=BLANC)
box(s5, Inches(0.18), Inches(1.4), W - Inches(0.18), Inches(0.06), ORANGE)

categories = [
    ("Note",         "Note gouvernance",              "20 ans",      BLEU_EDF),
    ("Présentation", "Solution / Métier / Contexte…", "5–20 ans",    RGBColor(0x2E,0x75,0xB6)),
    ("Parcours",     "Formation / Guide / Comm…",     "10–50 ans",   RGBColor(0x00,0x70,0xC0)),
    ("Support",      "Comité / Atelier",              "Élim–20 ans", ORANGE),
    ("Besoin",       "Cadrage / DAT / Gains…",        "10–20 ans",   RGBColor(0x2E,0x75,0xB6)),
    ("Solution",     "Tests / REX POC / Cadrage",     "20 ans",      BLEU_EDF),
]
col_w = (W - Inches(1)) / 3
for i, (typo, detail, delai, col) in enumerate(categories):
    cx = Inches(0.5) + (i % 3) * (col_w + Inches(0.1))
    cy = Inches(1.7) + (i // 3) * Inches(1.9)
    box(s5, cx, cy, col_w, Inches(1.7), col)
    txt(s5, typo,  cx, cy + Inches(0.1), col_w, Inches(0.5), size=18, bold=True,  color=BLANC, align=PP_ALIGN.CENTER)
    txt(s5, detail, cx, cy + Inches(0.55), col_w, Inches(0.7), size=13, color=BLANC, align=PP_ALIGN.CENTER)
    txt(s5, f"⏱ {delai}", cx, cy + Inches(1.2), col_w, Inches(0.4), size=13, bold=True, color=BLANC, align=PP_ALIGN.CENTER)

box(s5, 0, H - Inches(0.4), W, Inches(0.4), BLEU_EDF)
txt(s5, "EDF Archive Agent  •  IBM IA-THON 2025", Inches(0.3), H - Inches(0.38), W - Inches(0.6), Inches(0.36),
    size=11, color=BLANC, align=PP_ALIGN.CENTER)


# ── Slide 6 : Le LLM au cœur ─────────────────────────────────────────────────
s6 = blank_slide(prs)
bg(s6, BLANC)
box(s6, 0, 0, Inches(0.18), H, ORANGE)
box(s6, Inches(0.18), 0, W - Inches(0.18), Inches(1.4), BLEU_FONCE)
txt(s6, "LLaMA 3 : le cerveau de l'agent",
    Inches(0.5), Inches(0.2), W - Inches(1), Inches(1.1),
    size=32, bold=True, color=BLANC)
box(s6, Inches(0.18), Inches(1.4), W - Inches(0.18), Inches(0.06), ORANGE)

# Deux colonnes
box(s6, Inches(0.5), Inches(1.6), Inches(5.8), Inches(4.8), GRIS_CLAIR)
txt(s6, "Classification", Inches(0.6), Inches(1.7), Inches(5.6), Inches(0.5),
    size=18, bold=True, color=BLEU_EDF)
txt(s6, '→ Reçoit la taxonomie complète (20 entrées)\n→ Lit les 500 premiers caractères du doc\n→ Retourne un JSON structuré :\n\n   { "typologie": "Parcours",\n     "typologie_detaillee": "Guide utilisateur",\n     "confidence": 0.95 }',
    Inches(0.65), Inches(2.25), Inches(5.5), Inches(3.8),
    size=15, color=GRIS_TEXTE)

box(s6, Inches(6.8), Inches(1.6), Inches(5.8), Inches(4.8), GRIS_CLAIR)
txt(s6, "Résumé & Mots-clés", Inches(6.9), Inches(1.7), Inches(5.6), Inches(0.5),
    size=18, bold=True, color=BLEU_EDF)
txt(s6, '→ Lit les 1000 premiers caractères\n→ Génère un résumé en 2-3 phrases\n→ Extrait 8 mots-clés métier\n\n   { "summary": "Parcours de formation\n      pour nouveaux CEEC à EDF...",\n     "keywords": ["EDF", "archives",\n      "formation", "CEEC"...] }',
    Inches(6.95), Inches(2.25), Inches(5.5), Inches(3.8),
    size=15, color=GRIS_TEXTE)

box(s6, 0, H - Inches(0.4), W, Inches(0.4), BLEU_EDF)
txt(s6, "EDF Archive Agent  •  IBM IA-THON 2025", Inches(0.3), H - Inches(0.38), W - Inches(0.6), Inches(0.36),
    size=11, color=BLANC, align=PP_ALIGN.CENTER)


# ── Slide 7 : Résultats ───────────────────────────────────────────────────────
bullet_slide(prs, "Résultats & bénéfices", [
    ("✅", "Classification automatique en quelques secondes par document"),
    ("📁", "Fichiers organisés automatiquement dans les bons dossiers"),
    ("📊", "Rapport Excel avec 3 onglets : classification, synthèse, référentiel"),
    ("🎯", "Confiance LLM entre 0.85 et 0.95 sur les documents testés"),
    ("⚡", "Fonctionne 100% en local — aucune donnée envoyée dans le cloud"),
], accent=ORANGE)


# ── Slide 8 : Conclusion ──────────────────────────────────────────────────────
s8 = blank_slide(prs)
bg(s8, BLEU_FONCE)
box(s8, 0, 0, Inches(0.35), H, ORANGE)

txt(s8, "En résumé",
    Inches(0.7), Inches(0.6), W - Inches(1.4), Inches(0.8),
    size=40, bold=True, color=BLANC)

box(s8, Inches(0.7), Inches(1.55), W - Inches(1.4), Inches(0.05), ORANGE)

points = [
    "🧠  LLaMA 3 classifie et résume chaque document",
    "📚  Taxonomie officielle EDF — 20 typologies, délais de conservation corrects",
    "📁  Archivage automatique dans les bons dossiers",
    "📊  Rapport Excel complet généré automatiquement",
    "🔌  Orchestré via IBM watsonx Orchestrate",
]
for i, p in enumerate(points):
    txt(s8, p,
        Inches(0.9), Inches(1.9) + i * Inches(0.85), W - Inches(1.6), Inches(0.75),
        size=21, color=BLANC)

box(s8, 0, H - Inches(0.4), W, Inches(0.4), RGBColor(0x00, 0x30, 0x70))
txt(s8, "EDF Archive Agent  •  IBM IA-THON 2025",
    Inches(0.3), H - Inches(0.38), W - Inches(0.6), Inches(0.36),
    size=11, color=RGBColor(0x88, 0xAA, 0xDD), align=PP_ALIGN.CENTER)


# ── Export ────────────────────────────────────────────────────────────────────
out = "output/EDF_Archive_Agent_Presentation.pptx"
import os; os.makedirs("output", exist_ok=True)
prs.save(out)
print(f"OK - Presentation generee : {out}")
