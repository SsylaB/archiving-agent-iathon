"""
EDF Archival Taxonomy
Source: Classification table provided by EDF IA-THON brief
"""

TAXONOMY = [
    {
        "typologie": "Note",
        "typologie_detaillee": "Note gouvernance",
        "delai_conservation": "20 ans",
        "keywords": [
            "gouvernance", "note", "décision", "comité", "direction", "stratégie",
            "politique", "règlement", "charte", "délibération"
        ]
    },
    {
        "typologie": "Présentation",
        "typologie_detaillee": "Présentation solution",
        "delai_conservation": "10 ans",
        "keywords": [
            "solution", "architecture", "technique", "système", "plateforme",
            "déploiement", "infrastructure", "intégration", "POC", "prototype"
        ]
    },
    {
        "typologie": "Présentation",
        "typologie_detaillee": "Présentation métier",
        "delai_conservation": "5 ans",
        "keywords": [
            "métier", "processus", "activité", "département", "service", "équipe",
            "organisation", "workflow", "procédure", "opérationnel"
        ]
    },
    {
        "typologie": "Présentation",
        "typologie_detaillee": "Offre de service",
        "delai_conservation": "20 ans",
        "keywords": [
            "offre", "service", "prestation", "catalogue", "tarif", "contrat",
            "proposition commerciale", "devis", "forfait", "SLA"
        ]
    },
    {
        "typologie": "Présentation",
        "typologie_detaillee": "Organigramme",
        "delai_conservation": "20 ans",
        "keywords": [
            "organigramme", "hiérarchie", "structure", "organisation", "responsable",
            "manager", "directeur", "N+1", "périmètre managérial"
        ]
    },
    {
        "typologie": "Présentation",
        "typologie_detaillee": "Rôles des acteurs",
        "delai_conservation": "20 ans",
        "keywords": [
            "rôle", "acteur", "responsabilité", "RACI", "mission", "profil",
            "fiche de poste", "périmètre", "compétence", "attributions"
        ]
    },
    {
        "typologie": "Présentation",
        "typologie_detaillee": "Contexte",
        "delai_conservation": "20 ans",
        "keywords": [
            "contexte", "enjeux", "environnement", "marché", "réglementation",
            "objectifs", "vision", "cadrage", "périmètre projet"
        ]
    },
    {
        "typologie": "Parcours",
        "typologie_detaillee": "Parcours formation",
        "delai_conservation": "10 ans",
        "keywords": [
            "formation", "parcours", "apprentissage", "module", "e-learning",
            "session", "apprenant", "formateur", "compétence", "certification",
            "programme", "catalogue formation", "pédagogie", "tutorat"
        ]
    },
    {
        "typologie": "Parcours",
        "typologie_detaillee": "Fiche cas d'usage",
        "delai_conservation": "20 ans",
        "keywords": [
            "cas d'usage", "use case", "scénario", "utilisateur", "besoin",
            "fonctionnalité", "user story", "acceptance", "épic"
        ]
    },
    {
        "typologie": "Parcours",
        "typologie_detaillee": "Guide utilisateur",
        "delai_conservation": "20 ans",
        "keywords": [
            "guide", "utilisateur", "manuel", "tutoriel", "mode d'emploi",
            "pas à pas", "procédure", "aide", "FAQ", "documentation utilisateur"
        ]
    },
    {
        "typologie": "Parcours",
        "typologie_detaillee": "Communication",
        "delai_conservation": "50 ans",
        "keywords": [
            "communication", "message", "campagne", "diffusion", "annonce",
            "newsletter", "communiqué", "affichage", "sensibilisation"
        ]
    },
    {
        "typologie": "Support",
        "typologie_detaillee": "Support comité",
        "delai_conservation": "élimination",
        "keywords": [
            "comité", "réunion", "ordre du jour", "compte-rendu", "CR",
            "PV", "procès-verbal", "séance", "délibération comité"
        ]
    },
    {
        "typologie": "Support",
        "typologie_detaillee": "Support atelier",
        "delai_conservation": "20 ans",
        "keywords": [
            "atelier", "workshop", "brainstorming", "facilitation", "post-it",
            "miro", "retro", "sprint", "kanban", "whiteboard"
        ]
    },
    {
        "typologie": "Besoin",
        "typologie_detaillee": "Définition du besoin",
        "delai_conservation": "10 ans",
        "keywords": [
            "besoin", "expression", "recueil", "exigence", "spécification",
            "cahier des charges", "périmètre fonctionnel", "attendu", "objectif projet"
        ]
    },
    {
        "typologie": "Besoin",
        "typologie_detaillee": "Atelier",
        "delai_conservation": "10 ans",
        "keywords": [
            "atelier besoin", "co-construction", "idéation", "design thinking",
            "recueil besoin", "interview", "questionnaire", "enquête"
        ]
    },
    {
        "typologie": "Besoin",
        "typologie_detaillee": "Description solution technique",
        "delai_conservation": "20 ans",
        "keywords": [
            "description technique", "spécification technique", "DAT", "dossier architecture",
            "API", "base de données", "microservice", "cloud", "sécurité"
        ]
    },
    {
        "typologie": "Besoin",
        "typologie_detaillee": "Estimation gains",
        "delai_conservation": "20 ans",
        "keywords": [
            "gains", "estimation", "ROI", "bénéfices", "valeur", "économies",
            "chiffrage", "business case", "rentabilité", "impact"
        ]
    },
    {
        "typologie": "Solution",
        "typologie_detaillee": "Proposition cadrage",
        "delai_conservation": "20 ans",
        "keywords": [
            "cadrage", "proposition", "avant-projet", "faisabilité", "étude",
            "note de cadrage", "lancement", "kick-off", "initialisation"
        ]
    },
    {
        "typologie": "Solution",
        "typologie_detaillee": "Tests",
        "delai_conservation": "20 ans",
        "keywords": [
            "test", "recette", "validation", "UAT", "qualification", "jeu de test",
            "scénario test", "bug", "anomalie", "correctif"
        ]
    },
    {
        "typologie": "Solution",
        "typologie_detaillee": "REX POC",
        "delai_conservation": "20 ans",
        "keywords": [
            "REX", "retour d'expérience", "POC", "proof of concept", "bilan",
            "enseignements", "capitalisation", "lessons learned", "expérimentation"
        ]
    },
]


def get_all_typologies() -> list[dict]:
    return TAXONOMY


def get_taxonomy_summary() -> str:
    """Return a compact string summary for LLM prompts."""
    lines = []
    for entry in TAXONOMY:
        kw = ", ".join(entry["keywords"][:6])
        lines.append(
            f"- [{entry['typologie']} > {entry['typologie_detaillee']}] "
            f"(conservation: {entry['delai_conservation']}) "
            f"→ mots-clés: {kw}"
        )
    return "\n".join(lines)
