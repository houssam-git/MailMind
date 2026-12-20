from services.imap_service import GmailService

g = GmailService()
print("✅ Connecté | Corbeille :", g.dossier_corbeille, "| Brouillons :", g.dossier_brouillons)

dernier = g.dernier_uid()
m = g.lire_email(dernier)
print(f"Dernier e-mail : {m['expediteur']} | {m['objet']}")
print(m["corps"][:200], "\n")

print("⏳ Envoyez-vous un e-mail maintenant (2 min max)...")
if g.attendre_nouveaux(timeout=120):
    for uid in g.nouveaux_uids(dernier):
        n = g.lire_email(uid)
        print(f"📩 NOUVEAU : {n['expediteur']} | {n['objet']}")
else:
    print("Aucun nouvel e-mail reçu.")
g.fermer()