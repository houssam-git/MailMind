# 📬 MailMind n8n — gestion intelligente des e-mails

Automatisation n8n qui traite chaque nouvel e-mail Gmail grâce à l'IA générative :
- 🏷️ **classe** l'e-mail (8 catégories, priorité, besoin de réponse) ;
- 🗑️ **met à la corbeille** les promotions et le spam (seulement si l'IA est sûre à 90 % ou plus) ;
- ✍️ **prépare un brouillon de réponse** dans la langue et le ton de l'expéditeur (jamais envoyé automatiquement) ;
- ⚠️ **signale les cas douteux** avec un libellé « À vérifier ».

Projet académique — Module IA générative textuelle.
Auteurs : Houssam El Moutaqui · Ilham Berrada — Encadrante : Pr. Hassna Chaabi.

## ❓ Problème
Les boîtes mail débordent de promotions, de newsletters et de spam. Trier, supprimer et répondre à la main prend du temps chaque jour, et un e-mail urgent peut passer inaperçu.

![Architecture](architecture.png)

---

## 📁 Contenu du dossier

| Fichier | Rôle |
|---|---|
| `MailMind_workflow.json` | Le workflow n8n à importer |
| `README.md` | Ce guide d'installation et d'utilisation |
| `ENVIRONNEMENT_ET_DEPENDANCES.md` | Environnement technique et dépendances |
| `REGISTRE_CREDENTIALS.md` | Services, identifiants, droits et variables |
| `architecture.png` / `.svg` | Schéma de la chaîne d'automatisation |
| `TEST_TRANSFERABILITE.md` | Protocole et grille du test avec un utilisateur externe |

---

## ✅ Prérequis

- Windows, macOS ou Linux, 8 Go de RAM
- **Node.js 20 ou plus récent** → https://nodejs.org
- Un **compte Gmail**
- Un **compte Groq** (gratuit) → https://console.groq.com
- Un **compte Google Cloud** (gratuit, **aucune carte bancaire nécessaire**)

Durée d'installation estimée : 20 à 30 minutes.

---

## 🚀 Installation

### 1. Installer et lancer n8n
```bash
npm install -g n8n
n8n
```
Ouvrez http://localhost:5678 et créez votre compte propriétaire (compte **local**, sur votre machine).

> Si l'installation semble bloquée, elle est souvent seulement lente (beaucoup de paquets).
> Si elle a échoué : `npm uninstall -g n8n`, `npm cache clean --force`, puis réinstallez.
> Alternative sans installation : `npx n8n`.

### 2. Créer les credentials
Suivez **`REGISTRE_CREDENTIALS.md`** :
- **Gmail OAuth2** (projet Google Cloud, Client ID et Client Secret) ;
- **Groq** (clé API).

### 3. Créer les libellés Gmail
Dans Gmail, menu de gauche → **Libellés → +** :
- `MailMind-A-verifier`
- `MailMind-Traite`

### 4. Importer le workflow
Dans n8n : **Build a workflow** → menu **⋯** (en haut à droite) → **Import from File** → `MailMind_workflow.json`.

### 5. Associer les credentials
Ouvrez chaque nœud (double-clic) et choisissez le credential :

| Nœud | Credential |
|---|---|
| Gmail Trigger (nouvel e-mail) | Gmail OAuth2 |
| Gmail : mettre à la corbeille *(HTTP Request)* | Gmail OAuth2 (*Credential for Gmail OAuth2 API*) |
| Gmail : libellé À vérifier | Gmail OAuth2 |
| Gmail : libellé Traité | Gmail OAuth2 |
| Gmail : créer le brouillon | Gmail OAuth2 |
| Groq GPT-OSS 20B | Groq |
| Groq GPT-OSS 120B | Groq |

Puis, dans les deux nœuds de libellé : **Resource = Message**, **Operation = Add Label**, **Message ID = `{{ $json.id }}`**, et choisissez le libellé correspondant dans la liste (mode **Fixed**).

### 6. Personnaliser
Dans le nœud **Règles (listes noire et blanche)**, en haut du code :
```js
const SIGNATURE = 'Houssam';                       // prénom utilisé pour signer les brouillons
const LISTE_NOIRE = ['temu.com', 'shein.com', ...]; // domaines toujours indésirables
const LISTE_BLANCHE = ['gmail.com'];               // domaines jamais supprimés
```
Le seuil de suppression se règle dans **Agent Nettoyeur (décision)** : `const SEUIL_CONFIANCE = 0.9;`

### 7. Tester
1. Depuis une autre adresse, envoyez-vous un e-mail contenant une question.
2. Dans n8n, cliquez sur **Execute workflow**.
3. Les nœuds traversés deviennent verts, et un brouillon apparaît dans Gmail.

### 8. Activer
Basculez le workflow sur **Active** (ou **Publish**) en haut à droite et enregistrez (**Ctrl+S**).
Les nouveaux e-mails sont alors traités **automatiquement, toutes les minutes**, tant que n8n tourne.

---

## 📥 Données d'entrée (input)

Pour chaque nouvel e-mail de la boîte de réception, le Gmail Trigger fournit :

| Champ | Exemple | Utilisé pour |
|---|---|---|
| `id`, `threadId` | `1a2ab03f8af66db8` | Agir sur le bon message / le bon fil |
| `from` | `Yassine <yassine@gmail.com>` | Listes noire et blanche, ton de la réponse |
| `subject` | `Réunion projet` | Classification et brouillon |
| `text` | Corps de l'e-mail (1 500 premiers caractères) | Classification et brouillon |

Données de configuration : listes noire et blanche, signature, seuil de confiance (voir étape 6).

---

## 🧠 Prompts utilisés

**Agent Classificateur** (GPT-OSS 20B, température 0) :
```
Tu es un assistant expert qui classe des e-mails.
Catégories possibles : Important, Etudes, Personnel, Factures, Newsletter, Promo, Spam, Autre.
Réponds UNIQUEMENT avec un JSON de cette forme :
{"categorie": "...", "priorite": "haute|moyenne|basse", "besoin_reponse": true, "confiance": 0.95, "raison": "courte explication"}
Règles :
- besoin_reponse = true seulement si une vraie personne attend une réponse (question, demande, invitation).
- Les e-mails automatiques (notifications, alertes, publicités) n'ont jamais besoin de réponse.
- Promo = publicité commerciale. Newsletter = contenu d'information régulier.
- confiance = ta certitude entre 0 et 1.

De : {{ $json.nom }} <{{ $json.expediteur }}>
Objet : {{ $json.objet }}

{{ $json.corps }}
```

**Agent Rédacteur** (GPT-OSS 120B, température 0.4) :
```
Tu es l'assistant personnel de {{ $json.signature }}. Rédige une réponse à cet e-mail.
Règles :
- Réponds dans la MÊME LANGUE que l'e-mail reçu (français, arabe, darija, anglais...).
- Ton formel (vouvoiement) pour un professeur, une administration ou une entreprise ; amical (tutoiement) pour un ami ou la famille.
- Sois bref, poli et naturel.
- N'invente JAMAIS d'informations (dates, montants, disponibilités).
- N'accepte et ne refuse JAMAIS une invitation ou une demande à la place de l'utilisateur : écris [À COMPLÉTER : oui/non].
- Commence par une salutation, termine par la signature {{ $json.signature }}.
Écris UNIQUEMENT le texte de la réponse.

E-mail reçu de : {{ $json.nom }} <{{ $json.expediteur }}>
Objet : {{ $json.objet }}

{{ $json.corps }}
```

**Sortie attendue du Classificateur** (validée par le nœud *Analyser la classification*) :
```json
{"categorie": "Personnel", "priorite": "moyenne", "besoin_reponse": true, "confiance": 0.93, "raison": "Un ami propose un rendez-vous"}
```
Si le JSON est illisible ou la catégorie inconnue, l'e-mail est classé « Autre » avec une confiance de 0 : il n'est donc jamais mis à la corbeille.

---

## 📖 Utilisation au quotidien

| Ce que vous voyez dans Gmail | Signification | Votre action |
|---|---|---|
| E-mail dans la **Corbeille** | Promo ou spam détecté avec certitude | Rien. Récupérable pendant 30 jours si erreur |
| Libellé **MailMind-A-verifier** | Probable promo, mais l'IA hésite | Vérifier et supprimer à la main si besoin |
| Nouveau **brouillon** | Une réponse est attendue | Relire, compléter les `[À COMPLÉTER]`, envoyer |
| Libellé **MailMind-Traite** | E-mail classé, aucune action requise | Lire quand vous voulez |

Historique des traitements : onglet **Executions** du workflow dans n8n.

---

## 🛠️ Dépannage

| Problème | Solution |
|---|---|
| « Node was not executed » | Normal : l'e-mail a pris une autre branche du routage |
| Google : « Application non vérifiée » | Normal en mode test → *Paramètres avancés* → *Accéder à MailMind* |
| Google : « Accès bloqué » | L'adresse Gmail n'est pas dans les **utilisateurs tests** du projet Google Cloud |
| Nœud de libellé sur « Label → Get Many » | Remettre **Resource = Message** et **Operation = Add Label** |
| Libellé introuvable dans la liste | Créer d'abord le libellé dans Gmail, puis rouvrir la liste |
| Erreur Groq « model not found » | Choisir un modèle disponible sur https://console.groq.com/docs/models |
| Erreur Groq « rate limit » | Limite de l'offre gratuite atteinte : attendre quelques minutes |
| Google Cloud demande une carte bancaire | C'est l'essai gratuit de Google Cloud : fermer, il n'est pas nécessaire |

---

## 🔒 Sécurité et contrôle humain
- Aucun e-mail n'est **supprimé définitivement** : uniquement mis à la corbeille.
- Aucune réponse n'est **envoyée** : seulement des brouillons.
- Les expéditeurs en liste blanche ne sont **jamais** mis à la corbeille.
- Le Rédacteur n'accepte ni ne refuse rien à votre place (`[À COMPLÉTER : oui/non]`).
- Le JSON exporté **ne contient aucun secret** : chaque utilisateur crée ses propres credentials.

## ⚠️ Limites
- n8n doit rester lancé sur la machine (pas d'hébergement).
- Quotas de l'offre gratuite de Groq.
- Application Google en mode test : 100 utilisateurs tests maximum.

## 🔭 Perspectives
- Plateforme web multi-utilisateur (« Se connecter avec Google »)
- Hébergement 24 h/24
- Désabonnement automatique des newsletters
- Résumé quotidien par e-mail ou Telegram
