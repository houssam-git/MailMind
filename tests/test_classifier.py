from services.imap_service import GmailService
from agents.classifier import classifier

g = GmailService()
uids = g.client.search("ALL")[-5:]

for uid in uids:
    mail = g.lire_email(uid)
    r = classifier(mail)
    print(f"📩 {mail['expediteur']} | {mail['objet'][:50]}")
    print(f"   → {r['categorie']} | priorité {r['priorite']} | réponse : {r['besoin_reponse']} "
          f"| confiance {r['confiance']} | {r['source']} | protégé : {r['protege']}")
    print(f"   💬 {r['raison']}\n")
g.fermer()