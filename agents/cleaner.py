import config


def nettoyer(mail, classification, gmail, simulation=False):
    """Décide quoi faire d'un e-mail : 'corbeille', 'a_verifier' ou 'garder'."""
    cat = classification["categorie"]

    # Jamais toucher aux e-mails protégés ou utiles
    if classification["protege"] or cat not in ("Promo", "Spam"):
        return "garder"

    # Sûr à >= 90 % → corbeille, sinon → à vérifier par l'humain
    if classification["confiance"] >= config.SEUIL_CONFIANCE:
        action = "corbeille"
    else:
        action = "a_verifier"

    if not simulation:
        if action == "corbeille":
            gmail.mettre_corbeille(mail["uid"])
        else:
            gmail.ajouter_libelle(mail["uid"], "A_verifier")
    return action