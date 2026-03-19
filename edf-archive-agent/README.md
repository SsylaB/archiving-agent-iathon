# EDF Archive Agent — IBM IA-THON

Agent de classification automatique des documents d'archives EDF.

---

## Architecture

```
edf-archive-agent/
├── agent.py                  ← Orchestrateur principal (pipeline complet)
├── agents/
│   └── archive_agent.yaml    ← Définition agent IBM watsonx Orchestrate
├── tools/
│   ├── read_document.py      ← Extraction texte (PDF, DOCX, PPTX, TXT)
│   ├── classify_document.py  ← Classification taxonomie EDF
│   ├── summarize_document.py ← Résumé + mots-clés
│   └── generate_report.py    ← Rapport Excel formaté
├── knowledge/
│   └── taxonomy.py           ← Référentiel taxonomie EDF (20 entrées)
├── input/                    ← Dossier documents à classifier
├── output/                   ← Rapports générés
└── requirements.txt
```

---

## Installation

```bash
pip install -r requirements.txt
```

**Dépendances :**
- `python-docx` — lecture fichiers Word (.docx)
- `python-pptx` — lecture présentations PowerPoint (.pptx)
- `pdfplumber` — extraction texte PDF
- `openpyxl` — génération rapport Excel

---

## Utilisation

### Mode standalone (sans IBM watsonx)

```bash
# Placer les documents dans input/
python agent.py

# Avec dossiers personnalisés
python agent.py --input /chemin/docs --output /chemin/rapports
```

### Mode IBM watsonx Orchestrate

Déployer via la CLI `orchestrate` en pointant sur `agents/archive_agent.yaml`.
Les outils sont exposés comme fonctions Python décorées `@tool`.

---

## Taxonomie EDF

| Typologie | Typologie détaillée | Délai |
|-----------|---------------------|-------|
| Note | Note gouvernance | 20 ans |
| Présentation | Présentation solution | 10 ans |
| Présentation | Présentation métier | 5 ans |
| Présentation | Offre de service | 20 ans |
| Présentation | Organigramme | 20 ans |
| Présentation | Rôles des acteurs | 20 ans |
| Présentation | Contexte | 20 ans |
| Parcours | Parcours formation | 10 ans |
| Parcours | Fiche cas d'usage | 20 ans |
| Parcours | Guide utilisateur | 20 ans |
| Parcours | Communication | 50 ans |
| Support | Support comité | élimination |
| Support | Support atelier | 20 ans |
| Besoin | Définition du besoin | 10 ans |
| Besoin | Atelier | 10 ans |
| Besoin | Description solution technique | 20 ans |
| Besoin | Estimation gains | 20 ans |
| Solution | Proposition cadrage | 20 ans |
| Solution | Tests | 20 ans |
| Solution | REX POC | 20 ans |

---

## Pipeline de classification

```
Document
   │
   ▼
read_document
   │  extrait texte brut (PDF, DOCX, PPTX, TXT)
   ▼
classify_document
   │  scoring par mots-clés × taxonomie
   │  heuristiques nom de fichier (fallback)
   ▼
summarize_document
   │  extraction résumé + top 8 mots-clés
   ▼
generate_report
      rapport Excel 3 onglets :
      ① Classification complète (filtrable)
      ② Synthèse par typologie
      ③ Référentiel taxonomie
```

---

## Rapport Excel

Le rapport généré (`output/classification_report_YYYYMMDD_HHMMSS.xlsx`) contient :

- **Onglet 1 — Rapport de classification** : une ligne par fichier avec
  colonnes Fichier, Type, Typologie, Détail, Délai, Méthode, Confiance,
  Résumé, Mots-clés, Statut. Filtre automatique activé.
- **Onglet 2 — Synthèse** : agrégat par type de classification.
- **Onglet 3 — Référentiel taxonomie** : tableau de référence complet.

Couleur des délais de conservation :
- 🟢 Vert : 20 ans / 50 ans
- 🟡 Jaune : 5 ans / 10 ans
- 🔴 Rouge : élimination

---

## Formats supportés

| Extension | Librairie | Notes |
|-----------|-----------|-------|
| `.pdf` | pdfplumber | Extraction page par page |
| `.docx` | python-docx | Paragraphes + tableaux |
| `.pptx` | python-pptx | Texte par slide |
| `.txt` | built-in | Auto-détection encodage (UTF-8, Latin-1, CP1252) |
