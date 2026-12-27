# Registre des credentials et des variables — MailMind n8n

## 1. Vue d'ensemble

| # | Service | Type d'identifiant | Nœuds qui l'utilisent | Droits requis | Coût |
|---|---|---|---|---|---|
| 1 | **Gmail** (Google Cloud) | OAuth2 : **Client ID + Client Secret**, puis autorisation du compte Gmail | Gmail Trigger, Gmail : mettre à la corbeille (HTTP), Gmail : libellé À vérifier, Gmail : libellé Traité, Gmail : créer le brouillon | Lire les e-mails, les modifier (corbeille, libellés), créer des brouillons | Gratuit |
| 2 | **Groq** | **Clé API** (`gsk_...`) | Groq GPT-OSS 20B, Groq GPT-OSS 120B | Appeler les modèles de langage | Gratuit (quotas) |

> ⚠️ Les secrets ne sont **jamais** dans le fichier `MailMind_workflow.json` : n8n les stocke à part, chiffrés.
> Chaque nouvel utilisateur doit créer **ses propres** credentials.

---

## 2. Credential Gmail OAuth2 — étapes sur une nouvelle machine

### A. Projet Google Cloud (une seule fois)
1. https://console.cloud.google.com/projectcreate → créer un projet (ex. `MailMind-n8n`).
   *Si une bannière propose l'« essai gratuit » avec carte bancaire : **la fermer**, elle n'est pas nécessaire.*
2. Activer la **Gmail API** : https://console.cloud.google.com/apis/library/gmail.googleapis.com → **Activer**.
3. Écran de consentement : https://console.cloud.google.com/auth/overview → **Commencer**
   - Nom de l'application : `MailMind` · E-mail d'assistance : votre adresse
   - Audience : **Externe**
   - Coordonnées : votre adresse → accepter → **Créer**
4. **Audience → Utilisateurs tests → + Add users** : ajouter **chaque adresse Gmail** qui utilisera le workflow (100 maximum en mode test).
5. **Clients → + Créer un client**
   - Type : **Application Web** · Nom : `n8n`
   - **URI de redirection autorisé** :
     ```
     http://localhost:5678/rest/oauth2-credential/callback
     ```
   - **Créer** → copier le **Client ID** et le **Client Secret**.

### B. Dans n8n
1. **+ → Credential → Gmail OAuth2 API**
2. Coller le Client ID et le Client Secret.
3. **Sign in with Google** → choisir le compte Gmail → accepter.
   *Message « Application non vérifiée » : normal en mode test → **Paramètres avancés → Accéder à MailMind**.*
4. Vérifier : **Account connected**.

| Information | Où la trouver | Sensible ? |
|---|---|---|
| Client ID | Google Cloud → Google Auth Platform → Clients | Moyennement |
| Client Secret | Même endroit (affiché à la création) | **Oui, secret** |
| URI de redirection | `http://localhost:5678/rest/oauth2-credential/callback` | Non |

---

## 3. Credential Groq — étapes sur une nouvelle machine
1. https://console.groq.com → créer un compte (gratuit).
2. **API Keys → Create API Key** → copier la clé (elle n'est affichée qu'une fois).
3. Dans n8n : **+ → Credential → Groq** → coller la clé → **Save**.
4. Vérifier que les modèles existent : https://console.groq.com/docs/models

| Information | Où la trouver | Sensible ? |
|---|---|---|
| Clé API Groq | console.groq.com → API Keys | **Oui, secret** |

---

## 4. Variables du workflow (à adapter par chaque utilisateur)

| Variable | Nœud | Valeur par défaut | Rôle |
|---|---|---|---|
| `SIGNATURE` | Règles (listes noire et blanche) | `'Houssam'` | Prénom qui signe les brouillons |
| `LISTE_NOIRE` | Règles | `temu.com, shein.com, aliexpress.com, wish.com, jumia.ma` | Domaines classés Promo sans appel à l'IA |
| `LISTE_BLANCHE` | Règles | `gmail.com` | Domaines jamais mis à la corbeille |
| `SEUIL_CONFIANCE` | Agent Nettoyeur (décision) | `0.9` | Confiance minimale pour mettre à la corbeille |
| Poll Times | Gmail Trigger | `Every Minute` | Fréquence de vérification de la boîte |
| Search | Gmail Trigger | `in:inbox -from:me` | E-mails surveillés (on ignore ses propres envois) |
| Model | Groq GPT-OSS 20B | `openai/gpt-oss-20b`, température 0 | Modèle de classification |
| Model | Groq GPT-OSS 120B | `openai/gpt-oss-120b`, température 0.4 | Modèle de rédaction |
| Libellés | Gmail : libellé… | `MailMind-A-verifier`, `MailMind-Traite` | À créer d'abord dans Gmail |

---

## 5. Bonnes pratiques de sécurité
- Ne jamais partager le Client Secret ni la clé Groq (ni dans le JSON, ni par message, ni sur GitHub).
- En cas de fuite : régénérer la clé Groq, et supprimer puis recréer le client OAuth dans Google Cloud.
- L'accès Gmail peut être retiré à tout moment : https://myaccount.google.com/permissions
