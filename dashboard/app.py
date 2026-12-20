import os
import sys
import sqlite3
import pandas as pd
import streamlit as st
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from services import database
from services.securite import chiffrer
from services.imap_service import tester_connexion

st.set_page_config(page_title="MailMind", page_icon="📬", layout="wide")
database.init()


def lignes(texte):
    return [l.strip().lower() for l in texte.splitlines() if l.strip()]


# ================= CONNEXION / INSCRIPTION =================
def page_connexion():
    st.title("📬 MailMind")
    st.subheader("Votre assistant multi-agent pour Gmail")
    st.write("🏷️ Classe · 🗑️ Nettoie · ✍️ Prépare vos réponses — en temps réel")

    with st.expander("❓ Comment obtenir un mot de passe d'application ?"):
        st.markdown("""
1. Activez la **validation en 2 étapes** : https://myaccount.google.com/security
2. Créez un **mot de passe d'application** : https://myaccount.google.com/apppasswords
3. Copiez le code de 16 lettres.""")

    with st.form("connexion"):
        email = st.text_input("Adresse Gmail")
        mdp = st.text_input("Mot de passe d'application", type="password")
        nom = st.text_input("Prénom (pour signer vos réponses)")
        envoyer = st.form_submit_button("Se connecter / S'inscrire")

    if envoyer:
        email, mdp = email.strip().lower(), mdp.replace(" ", "")
        if not email or not mdp:
            st.error("Remplissez l'adresse et le mot de passe.")
            return
        with st.spinner("Vérification auprès de Gmail..."):
            valide = tester_connexion(email, mdp)
        if not valide:
            st.error("❌ Connexion refusée par Gmail. Vérifiez l'adresse et le mot de passe d'application.")
            return
        st.session_state.user_id = database.connecter_ou_inscrire(
            email, chiffrer(mdp), nom.strip() or email.split("@")[0])
        st.rerun()


# ================= TABLEAU DE BORD =================
def charger(user_id):
    with sqlite3.connect(config.DB_PATH) as c:
        return pd.read_sql("SELECT * FROM emails WHERE user_id=? ORDER BY date_traitement DESC",
                           c, params=(user_id,))


@st.fragment(run_every="10s")
def tableau_de_bord(user_id):
    st.title("📊 Tableau de bord")
    df = charger(user_id)
    if df.empty:
        st.info("Aucun e-mail traité pour l'instant. Les nouveaux e-mails apparaîtront ici automatiquement.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📩 Traités", len(df))
    c2.metric("🗑️ Supprimés", int((df["action"] == "corbeille").sum()))
    c3.metric("✍️ Brouillons", int((df["action"] == "brouillon").sum()))
    c4.metric("⚠️ À vérifier", int((df["action"] == "a_verifier").sum()))

    a, b = st.columns(2)
    a.subheader("Par catégorie")
    a.bar_chart(df["categorie"].value_counts())
    b.subheader("Actions des agents")
    b.bar_chart(df["action"].value_counts())

    st.subheader("✍️ Derniers brouillons préparés")
    for _, r in df[df["brouillon"].notna()].head(5).iterrows():
        with st.expander(f"{r['expediteur']} — {r['objet']}"):
            st.write(r["brouillon"])

    st.subheader("📋 Historique")
    st.dataframe(df[["date_traitement", "expediteur", "objet", "categorie", "priorite",
                     "confiance", "source", "action", "raison"]], hide_index=True)


# ================= PARAMÈTRES =================
def page_parametres(user):
    st.title("⚙️ Paramètres")
    wl, bl = user["whitelist"], user["blacklist"]
    with st.form("parametres"):
        nom = st.text_input("Prénom (signature des réponses)", user["nom"] or "")
        actif = st.toggle("MailMind activé", value=bool(user["actif"]))
        a, b = st.columns(2)
        with a:
            st.markdown("**✅ Liste blanche** — jamais supprimés")
            wl_dom = st.text_area("Domaines protégés (un par ligne)", "\n".join(wl.get("domaines", [])), key="wl_dom")
            wl_adr = st.text_area("Adresses protégées (une par ligne)", "\n".join(wl.get("adresses", [])), key="wl_adr")
        with b:
            st.markdown("**🚫 Liste noire** — supprimés automatiquement")
            bl_dom = st.text_area("Domaines indésirables (un par ligne)", "\n".join(bl.get("domaines", [])), key="bl_dom")
            bl_mots = st.text_area("Mots-clés indésirables (un par ligne)", "\n".join(bl.get("mots_cles", [])), key="bl_mots")
        if st.form_submit_button("💾 Enregistrer"):
            database.maj_parametres(user["id"], nom.strip(), actif,
                                    {"domaines": lignes(wl_dom), "adresses": lignes(wl_adr)},
                                    {"domaines": lignes(bl_dom), "mots_cles": lignes(bl_mots)})
            st.success("✅ Enregistré. Appliqué en moins d'une minute.")


# ================= HISTORIQUE =================
PERIODES = {"30 derniers jours": 30, "6 derniers mois": 180, "1 an": 365, "Tout": 0}


@st.fragment(run_every="3s")
def suivi_tache(user_id):
    t = database.derniere_tache(user_id)
    if not t:
        st.info("Aucune analyse lancée pour l'instant.")
        return
    res = json.loads(t["resultat"] or "{}")
    mode = "🔍 Simulation" if t["simulation"] else "🧹 Nettoyage réel"
    statuts = {"en_attente": "⏳ en attente", "en_cours": "⚙️ en cours", "termine": "✅ terminé", "erreur": "❌ erreur"}
    st.subheader(f"{mode} — {statuts.get(t['statut'], t['statut'])}")

    if t["total"]:
        st.progress(t["traites"] / t["total"], text=f"{t['traites']} / {t['total']} e-mails")
    if "erreur" in res:
        st.error(res["erreur"])

    s = res.get("stats", {})
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("🗑️ Corbeille", s.get("corbeille", 0))
    c2.metric("⚠️ À vérifier", s.get("a_verifier", 0))
    c3.metric("🏷️ Classés", s.get("libelle", 0) + s.get("brouillon", 0))
    c4.metric("🧠 Appels LLM", s.get("appels_llm", 0))
    c5.metric("⚡ Cache", s.get("cache", 0))

    if res.get("top"):
        st.markdown("**Top expéditeurs indésirables**")
        st.dataframe(pd.DataFrame(res["top"], columns=["Domaine", "E-mails"]), hide_index=True)


def page_historique(user):
    st.title("🧹 Nettoyer l'historique")
    st.write("Analysez vos anciens e-mails. Commencez **toujours par une simulation** : rien n'est modifié.")
    periode = st.selectbox("Période", list(PERIODES))
    occupe = database.tache_active(user["id"])

    a, b = st.columns(2)
    if a.button("🔍 Lancer la simulation", disabled=occupe):
        database.creer_tache(user["id"], PERIODES[periode], simulation=True)
        st.rerun()
    confirme = b.checkbox("J'ai vérifié la simulation")
    if b.button("🧹 Appliquer le nettoyage", type="primary", disabled=occupe or not confirme):
        database.creer_tache(user["id"], PERIODES[periode], simulation=False)
        st.rerun()

    if occupe:
        st.warning("Une analyse est en cours. Les nouveaux e-mails continuent d'être traités en temps réel.")
    st.caption("ℹ️ Les e-mails déjà classés en corbeille restent récupérables 30 jours dans Gmail.")
    st.divider()
    suivi_tache(user["id"])



# ================= NAVIGATION =================
if "user_id" not in st.session_state:
    page_connexion()
else:
    user = database.get_utilisateur(st.session_state.user_id)
    if user is None:
        del st.session_state.user_id
        st.rerun()
    with st.sidebar:
        st.markdown(f"👤 **{user['nom']}**  \n{user['email']}")
        st.markdown("🟢 MailMind actif" if user["actif"] else "⏸️ MailMind désactivé")
        page = st.radio("Navigation", ["📊 Tableau de bord", "🧹 Nettoyer l'historique", "⚙️ Paramètres"])
        if st.button("🚪 Déconnexion"):
            del st.session_state.user_id
            st.rerun()
    if page == "📊 Tableau de bord":
        tableau_de_bord(user["id"])
    elif page == "🧹 Nettoyer l'historique":
        page_historique(user)
    else:
        page_parametres(user)