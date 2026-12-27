# Environnement technique et dépendances — MailMind n8n

## 1. Environnement de développement et de test

| Élément | Valeur |
|---|---|
| Système | Windows 11 |
| Processeur | Intel Core i5-7300U (2 cœurs, 4 threads) |
| Mémoire | 8 Go de RAM |
| Carte graphique | Aucune dédiée (non nécessaire : l'IA tourne chez Groq) |
| Node.js | v24.14.1 (minimum requis : v20) |
| npm | 10.2.4 |
| n8n | Community Edition, auto-hébergé en local — version : `______` (`n8n --version`) |
| Mode d'exécution | Local, http://localhost:5678 |
| Navigateur | Google Chrome |

## 2. Dépendances logicielles

| Dépendance | Rôle | Installation | Coût |
|---|---|---|---|
| **Node.js** | Fait tourner n8n | https://nodejs.org (LTS) | Gratuit |
| **n8n** (Community Edition) | Moteur d'automatisation | `npm install -g n8n` | Gratuit |

Aucune autre bibliothèque à installer : tous les nœuds utilisés sont **intégrés à n8n**.

## 3. Nœuds n8n utilisés

| Nœud | Type n8n | Rôle dans la chaîne |
|---|---|---|
| Gmail Trigger | `n8n-nodes-base.gmailTrigger` | Déclencheur : nouvel e-mail (toutes les minutes) |
| Code (×3) | `n8n-nodes-base.code` | Règles, analyse du JSON du LLM, décision du Nettoyeur |
| If | `n8n-nodes-base.if` | Saute l'IA si l'e-mail est déjà classé par règle |
| Basic LLM Chain (×2) | `@n8n/n8n-nodes-langchain.chainLlm` | Agents Classificateur et Rédacteur |
| Groq Chat Model (×2) | `@n8n/n8n-nodes-langchain.lmChatGroq` | Modèles GPT-OSS 20B et 120B |
| Switch | `n8n-nodes-base.switch` | Orchestrateur : routage vers 4 branches |
| HTTP Request | `n8n-nodes-base.httpRequest` | Mise à la corbeille via l'API Gmail |
| Gmail (×3) | `n8n-nodes-base.gmail` | Ajout de libellés, création de brouillons |

## 4. Services externes

| Service | Utilisation | Offre |
|---|---|---|
| **Gmail API** (Google Cloud) | Lire les e-mails, corbeille, libellés, brouillons | Gratuit, sans carte bancaire |
| **Groq API** | Modèles `openai/gpt-oss-20b` (classification) et `openai/gpt-oss-120b` (rédaction) | Offre gratuite avec quotas |

## 5. Ports et réseau
- Port local **5678** (interface n8n)
- Accès internet sortant requis vers `gmail.googleapis.com`, `oauth2.googleapis.com` et `api.groq.com`
- Aucun port à ouvrir vers l'extérieur

## 6. Coût total
**0 €** — tous les outils et services sont utilisés dans leur version gratuite.
