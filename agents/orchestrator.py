from typing import TypedDict
from langgraph.graph import StateGraph, END
from agents.classifier import classifier
from agents.cleaner import nettoyer
from agents.writer import rediger


class Etat(TypedDict, total=False):
    mail: dict
    utilisateur: dict
    simulation: bool          # True = les agents décident mais ne touchent à rien
    autoriser_reponse: bool   # False = pas de brouillon (vieux e-mails)
    classification: dict
    action: str
    brouillon: str


def construire_graphe(gmail):

    def noeud_classificateur(etat):
        if etat.get("classification"):  # déjà classé (cache)
            return {"classification": etat["classification"]}
        return {"classification": classifier(etat["mail"], etat["utilisateur"])}

    def noeud_nettoyeur(etat):
        return {"action": nettoyer(etat["mail"], etat["classification"], gmail,
                                   simulation=etat.get("simulation", False))}

    def noeud_redacteur(etat):
        return {"brouillon": rediger(etat["mail"], etat["classification"], gmail, etat["utilisateur"],
                                     simulation=etat.get("simulation", False))}

    def noeud_libelle(etat):
        if not etat.get("simulation", False):
            gmail.ajouter_libelle(etat["mail"]["uid"], etat["classification"]["categorie"])
        return {"action": "brouillon" if etat.get("brouillon") else "libelle"}

    def routeur(etat):
        c = etat["classification"]
        if c["categorie"] in ("Promo", "Spam"):
            return "nettoyeur"
        if c["besoin_reponse"] and etat.get("autoriser_reponse", True):
            return "redacteur"
        return "libelle"

    g = StateGraph(Etat)
    g.add_node("classificateur", noeud_classificateur)
    g.add_node("nettoyeur", noeud_nettoyeur)
    g.add_node("redacteur", noeud_redacteur)
    g.add_node("libelle", noeud_libelle)

    g.set_entry_point("classificateur")
    g.add_conditional_edges("classificateur", routeur,
                            {"nettoyeur": "nettoyeur", "redacteur": "redacteur", "libelle": "libelle"})
    g.add_conditional_edges("nettoyeur", lambda e: "libelle" if e["action"] == "garder" else END,
                            {"libelle": "libelle", END: END})
    g.add_edge("redacteur", "libelle")
    g.add_edge("libelle", END)
    return g.compile()