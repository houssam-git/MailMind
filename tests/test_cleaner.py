from services.imap_service import GmailService
from agents.classifier import classifier
from agents.cleaner import nettoyer

g = GmailService()
uids = g.client.search("ALL")[-15:]

for uid in uids:
    mail = g.lire_email(uid)
    c = classifier(mail)
    action = nettoyer(mail, c, g, simulation=True)
    icone = {"corbeille": "🗑️", "a_verifier": "⚠️", "garder": "✅"}[action]
    print(f"{icone} {action:10} | {c['categorie']:10} | {mail['expediteur'][:35]:35} | {mail['objet'][:40]}")
g.fermer()