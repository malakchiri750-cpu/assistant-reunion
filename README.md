# Assistant de réunion
Un robot rejoint la réunion (Teams, Meet, Zoom), Claude rédige
le compte rendu, téléchargeable en PDF.

## Fonctionnement
Lien de réunion → transcription (Recall.ai) → résumé (Claude) → PDF

## Lancer (Windows)
pip install anthropic streamlit fpdf2
Définir ANTHROPIC_API_KEY et RECALL_API_KEY (compte Recall en région UE)
python -m streamlit run app.py

## Limites
Projet d'apprentissage, réalisé avec l'aide de Claude.
Le compte rendu doit être relu. Participants à prévenir avant d'enregistrer.
