# 📬 MailMind

Système multi-agent qui gère votre boîte Gmail en temps réel grâce à l'IA générative :
classification, nettoyage des e-mails inutiles et brouillons de réponse adaptés au ton de l'expéditeur.

## ✨ Fonctionnalités
- 🏷️ **Classificateur** : catégorie, priorité, besoin de réponse (règles + LLM)
- 🗑️ **Nettoyeur** : corbeille pour les promos/spam (liste blanche, seuil de confiance 90 %)
- ✍️ **Rédacteur** : brouillons dans la langue et le ton de l'e-mail (jamais envoyés automatiquement)
- 🧭 **Orchestrateur** : coordination des agents avec LangGraph
- ⚡ Traitement en temps réel (IMAP IDLE) et nettoyage de l'historique avec simulation
- 👥 Multi-utilisateur, identifiants chiffrés (Fernet)

## 🛠️ Technologies
Python · LangGraph · LangChain · Groq (GPT-OSS) · IMAP · SQLite · Streamlit · cryptography

## 🚀 Installation
```bash
git clone https://github.com/<votre-pseudo>/MailMind.git
cd MailMind
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Copiez `.env.example` en `.env` et remplissez :
- `GROQ_API_KEY` : clé sur https://console.groq.com
- `SECRET_KEY` : `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`

## ▶️ Lancement
```bash
python main.py                     # terminal 1 : service des agents
streamlit run dashboard/app.py     # terminal 2 : interface
```
Connectez-vous avec votre adresse Gmail et un **mot de passe d'application**
(validation en 2 étapes requise : https://myaccount.google.com/apppasswords).

## 📊 Évaluation
```bash
python -m tests.evaluation
```
Compare le système multi-agent à un agent unique sur 25 e-mails annotés.

## 🔒 Sécurité
- Les brouillons ne sont jamais envoyés sans validation humaine
- Les suppressions vont dans la corbeille (récupérables 30 jours)
- Les mots de passe sont chiffrés, le fichier `.env` n'est jamais publié

## 📚 Contexte
Projet académique — module IA générative textuelle.