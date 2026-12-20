import json
import time
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import config
from services import database
from services.securite import dechiffrer
from services.imap_service import GmailService
from agents.orchestrator import construire_graphe

PAUSE_LLM = 2  # secondes entre 2 appels au LLM (respect des limites gratuites)
DOMAINES_PUBLICS = {"gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "yahoo.fr", "live.com"}


def _recent(mail, jours=7):
    try:
        d = parsedate_to_datetime(mail["date"])
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - d).days < jours
    except Exception:
        return False


def traiter_historique(tache):
    user = database.get_utilisateur(tache["user_id"])
    simulation = bool(tache["simulation"])
    stats, indesirables, cache = Counter(), Counter(), {}
    gmail = None

    def resultat():
        return json.dumps({"stats": dict(stats), "top": indesirables.most_common(10)})

    try:
        gmail = GmailService(user["email"], dechiffrer(user["mdp_chiffre"]))
        graphe = construire_graphe(gmail)
        uids = sorted(gmail.uids_depuis(tache["jours"]), reverse=True)  # plus récents d'abord
        database.maj_tache(tache["id"], statut="en_cours", total=len(uids), traites=0)
        print(f"🧹 [{user['email']}] {'Simulation' if simulation else 'Nettoyage'} de {len(uids)} e-mails")

        for i, uid in enumerate(uids, 1):
            try:
                if not simulation and database.deja_traite(user["id"], uid):
                    stats["deja_traites"] += 1
                    continue
                mail = gmail.lire_email(uid)
                if not mail or mail["expediteur"] == user["email"].lower():
                    continue

                domaine = mail["expediteur"].split("@")[-1]
                etat = {"mail": mail, "utilisateur": user, "simulation": simulation,
                        "autoriser_reponse": _recent(mail)}

                # Cache : même domaine déjà classé avec certitude → pas d'appel LLM
                if domaine in cache and mail["expediteur"] not in user["whitelist"].get("adresses", []):
                    etat["classification"] = dict(cache[domaine], source="cache",
                                                  raison=f"Même domaine déjà classé ({domaine})")
                    stats["cache"] += 1

                r = graphe.invoke(etat)
                c = r["classification"]

                if c["source"] == "llm":
                    stats["appels_llm"] += 1
                    if (c["categorie"] in ("Promo", "Spam", "Newsletter")
                            and c["confiance"] >= config.SEUIL_CONFIANCE
                            and not c["protege"] and domaine not in DOMAINES_PUBLICS):
                        cache[domaine] = c
                    time.sleep(PAUSE_LLM)

                stats[r["action"]] += 1
                if r["action"] in ("corbeille", "a_verifier"):
                    indesirables[domaine] += 1
                if not simulation:
                    database.enregistrer(user["id"], mail, c, r["action"], r.get("brouillon"))
            except Exception as e:
                stats["erreurs"] += 1
                print(f"❌ [historique] e-mail {uid} : {e}")

            if i % 10 == 0 or i == len(uids):
                database.maj_tache(tache["id"], traites=i, resultat=resultat())

        database.maj_tache(tache["id"], statut="termine", traites=len(uids), resultat=resultat())
        print(f"✅ [{user['email']}] Historique terminé : {dict(stats)}")
    except Exception as e:
        database.maj_tache(tache["id"], statut="erreur", resultat=json.dumps({"erreur": str(e)}))
        print(f"❌ [historique] {e}")
    finally:
        if gmail:
            gmail.fermer()