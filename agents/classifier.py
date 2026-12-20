import config
from services.llm import demander_json


def _correspond(domaine, liste):
    return any(domaine == d or domaine.endswith("." + d) for d in liste)


PROMPT = f"""Tu es un assistant expert qui classe des e-mails.
Catégories possibles : {", ".join(config.CATEGORIES)}.
Réponds UNIQUEMENT avec un JSON de cette forme :
{{"categorie": "...", "priorite": "haute|moyenne|basse", "besoin_reponse": true, "confiance": 0.95, "raison": "courte explication"}}
Règles :
- besoin_reponse = true seulement si une vraie personne attend une réponse (question, demande, invitation).
- Les e-mails automatiques (notifications, alertes, publicités) n'ont jamais besoin de réponse.
- Promo = publicité commerciale. Newsletter = contenu d'information régulier.
- confiance = ta certitude entre 0 et 1."""


def classifier(mail, utilisateur):
    wl, bl = utilisateur["whitelist"], utilisateur["blacklist"]
    adresse = mail["expediteur"]
    domaine = adresse.split("@")[-1]
    protege = _correspond(domaine, wl.get("domaines", [])) or adresse in wl.get("adresses", [])

    if not protege and _correspond(domaine, bl.get("domaines", [])):
        return {"categorie": "Promo", "priorite": "basse", "besoin_reponse": False,
                "confiance": 1.0, "raison": f"Domaine en liste noire ({domaine})",
                "source": "regle", "protege": False}

    contenu = (f"De : {mail['nom']} <{adresse}>\nObjet : {mail['objet']}\n"
               f"Lien de désabonnement : {mail['desabonnement']}\n\n{mail['corps'][:1500]}")
    try:
        r = demander_json(PROMPT, contenu)
    except Exception as e:
        print(f"❌ Erreur classification : {e}")
        r = {}
    try:
        confiance = float(r.get("confiance", 0))
    except (TypeError, ValueError):
        confiance = 0.0

    besoin_reponse = bool(r.get("besoin_reponse", False))
    if "noreply" in adresse or "no-reply" in adresse:
        besoin_reponse = False

    return {
        "categorie": r.get("categorie") if r.get("categorie") in config.CATEGORIES else "Autre",
        "priorite": r.get("priorite", "moyenne"),
        "besoin_reponse": besoin_reponse,
        "confiance": confiance,
        "raison": r.get("raison", "Erreur LLM"),
        "source": "llm",
        "protege": protege,
    }