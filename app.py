import json, os, time, urllib.request
from datetime import datetime
import anthropic
import streamlit as st
from fpdf import FPDF

URL = "https://eu-central-1.recall.ai/api/v1/bot/"
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

def recall(adresse, donnees=None):
    demande = urllib.request.Request(
        adresse,
        data=json.dumps(donnees).encode("utf-8") if donnees else None,
        headers={"Authorization": "Token " + os.environ["RECALL_API_KEY"],
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(demande) as r:
        return json.load(r)

def attendre_texte(bot_id):
    for essai in range(480):  # 2 heures maximum
        time.sleep(15)
        infos = recall(URL + bot_id + "/")
        etats = infos.get("status_changes")
        if etats and etats[-1]["code"] == "fatal":
            raise RuntimeError("L'assistant a rencontré une erreur.")
        try:
            lien = infos["recordings"][0]["media_shortcuts"]["transcript"]["data"]["download_url"]
        except (IndexError, KeyError, TypeError):
            continue
        if lien:
            with urllib.request.urlopen(lien) as r:
                morceaux = json.load(r)
            return "\n".join(
                f"{m['participant']['name'] or 'Inconnu'} : {' '.join(x['text'] for x in m['words'])}"
                for m in morceaux
            )
    raise RuntimeError("Aucun texte reçu.")

def resumer(reunion):
    consigne = f"""Réunion du {datetime.now():%d/%m/%Y}. Fais le compte rendu :
- Résumé (2 phrases)
- Décisions
- Tâches : qui, quoi, pour quand (avec la vraie date)
N'invente rien.
Pas de tableau : utilise des listes avec des tirets.
Si une tâche n'a pas de responsable, signale-le dans le résumé."""
    reponse = client.messages.create(
        model="claude-haiku-5-5", max_tokens=2000,
        messages=[{"role": "user", "content": consigne + "\n\n" + reunion}],
    )
    return "".join(b.text for b in reponse.content if b.type == "text")

def faire_pdf(texte):
    pdf = FPDF()
    pdf.add_page()
    pdf.add_font("Arial", "", r"C:\Windows\Fonts\arial.ttf")  # gère les accents et le €
    pdf.add_font("Arial", "B", r"C:\Windows\Fonts\arialbd.ttf")
    for ligne in texte.splitlines():
        titre = ligne.startswith("#") or ligne.startswith("**")
        ligne = ligne.replace("**", "").lstrip("# ")
        pdf.set_font("Arial", "B" if titre else "", 13 if titre else 11)
        if ligne.strip():
            pdf.multi_cell(0, 7, ligne, new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.ln(4)
    return bytes(pdf.output())

# ----- La page -----
st.title("Assistant de réunion")
lien = st.text_input("Collez le lien de la réunion")
accord = st.checkbox("Les participants sont d'accord pour être enregistrés")

if st.button("Envoyer l'assistant"):
    st.session_state.pop("cr", None)
    if not lien or not accord:
        st.warning("Collez le lien et cochez la case.")
    else:
        try:
            bot = recall(URL, {
                "meeting_url": lien.strip(),
                "bot_name": "Assistant de réunion (enregistrement)",
                "recording_config": {"transcript": {"provider": {"recallai_streaming": {}}}},
            })
            with st.spinner("Admettez l'assistant dans la réunion et laissez cette page ouverte. "
                            "Le compte rendu arrive après la fin."):
                reunion = attendre_texte(bot["id"])
                if not reunion:
                    raise RuntimeError("Personne n'a parlé.")
                st.session_state.cr = resumer(reunion)
        except Exception as e:
            st.error(f"Problème : {e}")

if "cr" in st.session_state:
    st.success("Compte rendu prêt. Relisez-le avant de le partager.")
    st.markdown(st.session_state.cr)
    st.download_button("Télécharger en PDF", faire_pdf(st.session_state.cr),
                       file_name="compte_rendu.pdf", mime="application/pdf")