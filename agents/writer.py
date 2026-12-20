import config
from services.llm import demander


def _prompt(nom):
    return f"""Tu es l'assistant personnel de {nom}. Tu rédiges des réponses à ses e-mails.
Règles :
- Réponds dans la MÊME LANGUE que l'e-mail reçu (français, arabe, darija, anglais...).
- Adapte le ton : formel (vouvoiement) pour un professeur, une administration ou une entreprise ;
  amical (tutoiement) pour un ami ou la famille.
- Sois bref, poli et naturel, comme un humain.
- N'invente JAMAIS d'informations (dates, montants, disponibilités).
- N'accepte et ne refuse JAMAIS une invitation, un rendez-vous ou une demande à la place de l'utilisateur :
  écris [À COMPLÉTER : oui/non] à l'endroit de la décision.
- Commence par une salutation, termine par une signature avec le prénom {nom}.
Écris UNIQUEMENT le texte de la réponse, sans objet ni commentaire."""


def rediger(mail, classification, gmail, utilisateur, simulation=False):
    if not classification["besoin_reponse"]:
        return None
    nom = utilisateur.get("nom") or "l'utilisateur"
    contenu = (f"E-mail reçu de : {mail['nom']} <{mail['expediteur']}>\n"
               f"Catégorie : {classification['categorie']}\nObjet : {mail['objet']}\n\n"
               f"{mail['corps'][:2000]}")
    try:
        reponse = demander(_prompt(nom), contenu, modele=config.GROQ_MODEL_REDACTION).strip()
    except Exception as e:
        print(f"❌ Erreur rédaction : {e}")
        return None
    if not simulation:
        gmail.creer_brouillon(mail, reponse)
    return reponse