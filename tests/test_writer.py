from services.imap_service import GmailService
from agents.classifier import classifier
from agents.writer import rediger

g = GmailService()
mail = g.lire_email(g.dernier_uid())
c = classifier(mail)
print(f"📩 {mail['expediteur']} | {mail['objet']}")
print(f"   → {c['categorie']} | besoin de réponse : {c['besoin_reponse']}\n")

reponse = rediger(mail, c, g, simulation=False)
if reponse:
    print("✍️ Brouillon créé dans Gmail :\n")
    print(reponse)
else:
    print("Pas de réponse nécessaire.")
g.fermer()