# Assistant de réunion

Un robot rejoint la réunion en ligne, Claude rédige le compte rendu, téléchargeable en PDF. Testé avec Google Meet.

## Fonctionnement

Lien de réunion → transcription (Recall.ai) → résumé (Claude) → PDF

## Lancer (Windows)

1. Installer les bibliothèques : `pip install anthropic streamlit fpdf2`

2. Définir les variables `ANTHROPIC_API_KEY` et `RECALL_API_KEY` (compte Recall en région UE).

Lancer : `python -m streamlit run app.py`

## Limites

Projet d'apprentissage, réalisé avec l'aide de Claude.

Le compte rendu doit être relu. Les participants doivent être prévenus avant l'enregistrement.
