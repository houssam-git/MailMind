import time
import threading
from services import database
from services.securite import dechiffrer
from services.imap_service import GmailService
from agents.orchestrator import construire_graphe
from agents.historique import traiter_historique

ICONES = {"corbeille": "🗑️", "a_verifier": "⚠️", "brouillon": "✍️", "libelle": "🏷️"}


def traiter(gmail, graphe, user, uid):
    if database.deja_traite(user["id"], uid):
        return
    mail = gmail.lire_email(uid)
    if not mail or mail["expediteur"] == user["email"].lower():
        return
    r = graphe.invoke({"mail": mail, "utilisateur": user})
    c = r["classification"]
    database.enregistrer(user["id"], mail, c, r["action"], r.get("brouillon"))
    print(f"[{user['email']}] {ICONES.get(r['action'], '•')} {r['action']:10} | "
          f"{c['categorie']:10} | {mail['expediteur'][:30]:30} | {mail['objet'][:35]}")


def worker(user_id, stop):
    """Surveille la boîte d'UN utilisateur en temps réel."""
    while not stop.is_set():
        user = database.get_utilisateur(user_id)
        if not user or not user["actif"]:
            return
        gmail = None
        try:
            gmail = GmailService(user["email"], dechiffrer(user["mdp_chiffre"]))
            graphe = construire_graphe(gmail)
            dernier = user["dernier_uid"] or gmail.dernier_uid()
            database.set_dernier_uid(user_id, dernier)
            print(f"🚀 [{user['email']}] en écoute")
            while not stop.is_set():
                user = database.get_utilisateur(user_id)
                if not user["actif"]:
                    print(f"⏸️ [{user['email']}] désactivé")
                    return
                for uid in gmail.nouveaux_uids(dernier):
                    try:
                        traiter(gmail, graphe, user, uid)
                    except Exception as e:
                        print(f"❌ [{user['email']}] e-mail {uid} : {e}")
                    dernier = uid
                    database.set_dernier_uid(user_id, uid)
                gmail.attendre_nouveaux(timeout=60)
        except Exception as e:
            print(f"⚠️ [user {user_id}] {e} → nouvelle tentative dans 15 s")
            stop.wait(15)
        finally:
            if gmail:
                gmail.fermer()


def main():
    database.init()
    database.reprendre_taches()
    threads = {}          # user_id -> (thread, stop_event)
    taches_lancees = set()
    print("⚙️ Service MailMind démarré (Ctrl+C pour arrêter)")
    try:
        while True:
            # 1) Temps réel : un thread par utilisateur actif
            actifs = {u["id"] for u in database.utilisateurs_actifs()}
            for user_id in actifs:
                if user_id not in threads or not threads[user_id][0].is_alive():
                    stop = threading.Event()
                    t = threading.Thread(target=worker, args=(user_id, stop), daemon=True)
                    t.start()
                    threads[user_id] = (t, stop)
            for user_id in list(threads):
                if user_id not in actifs:
                    threads[user_id][1].set()
                    del threads[user_id]

            # 2) Nettoyage d'historique demandé depuis l'interface
            for t in database.taches_en_attente():
                if t["id"] not in taches_lancees:
                    taches_lancees.add(t["id"])
                    database.maj_tache(t["id"], statut="en_cours")
                    threading.Thread(target=traiter_historique, args=(t,), daemon=True).start()

            time.sleep(5)
    except KeyboardInterrupt:
        for _, stop in threads.values():
            stop.set()
        print("\n👋 Service arrêté.")


if __name__ == "__main__":
    main()