import re
import email
from email.header import decode_header
from email.message import EmailMessage
from email.utils import parseaddr, make_msgid, formatdate
from imapclient import IMAPClient
import config
from datetime import date, timedelta


def decoder(texte):
    if not texte:
        return ""
    resultat = ""
    for contenu, encodage in decode_header(texte):
        if isinstance(contenu, bytes):
            resultat += contenu.decode(encodage or "utf-8", errors="ignore")
        else:
            resultat += contenu
    return resultat


def extraire_corps(msg):
    texte, html = "", ""
    for part in msg.walk():
        if part.get_content_maintype() == "multipart" or part.get_content_disposition() == "attachment":
            continue
        payload = part.get_payload(decode=True)
        if not payload:
            continue
        contenu = payload.decode(part.get_content_charset() or "utf-8", errors="ignore")
        if part.get_content_type() == "text/plain" and not texte:
            texte = contenu
        elif part.get_content_type() == "text/html" and not html:
            html = contenu
    if not texte and html:
        texte = re.sub(r"<[^>]+>", " ", html)
    texte = re.sub(r"\s+", " ", texte)
    return texte.strip()[:3000]


def tester_connexion(email, mot_de_passe):
    try:
        with IMAPClient(config.IMAP_SERVER, ssl=True, timeout=15) as c:
            c.login(email, mot_de_passe)
        return True
    except Exception as e:
        print(f"❌ Erreur de connexion Gmail : {e}")
        return False


class GmailService:
    def __init__(self, email_adresse, mot_de_passe):
        self.email = email_adresse.lower()
        self.client = IMAPClient(config.IMAP_SERVER, ssl=True)
        self.client.login(email_adresse, mot_de_passe)
        self.dossier_corbeille = self.client.find_special_folder(b"\\Trash")
        self.dossier_brouillons = self.client.find_special_folder(b"\\Drafts")
        self.client.select_folder("INBOX")

    def dernier_uid(self):
        uids = self.client.search("ALL")
        return max(uids) if uids else 0

    def uids_depuis(self, jours):
        """UIDs des e-mails des X derniers jours (0 = tous)."""
        if jours:
            return self.client.search(["SINCE", date.today() - timedelta(days=jours)])
        return self.client.search("ALL")

    def nouveaux_uids(self, depuis_uid):
        uids = self.client.search(["UID", f"{depuis_uid + 1}:*"])
        return [u for u in uids if u > depuis_uid]

    def lire_email(self, uid):
        data = self.client.fetch([uid], ["BODY.PEEK[]"])  # PEEK = ne marque pas comme lu
        if uid not in data:
            return None
        msg = email.message_from_bytes(data[uid][b"BODY[]"])
        nom, adresse = parseaddr(decoder(msg["From"]))
        return {
            "uid": uid,
            "message_id": msg["Message-ID"] or "",
            "nom": nom,
            "expediteur": adresse.lower(),
            "objet": decoder(msg["Subject"]),
            "date": msg["Date"] or "",
            "corps": extraire_corps(msg),
            "desabonnement": msg["List-Unsubscribe"] is not None,
        }

    def mettre_corbeille(self, uid):
        self.client.move([uid], self.dossier_corbeille)

    def ajouter_libelle(self, uid, libelle):
        nom = f"MailMind/{libelle}"
        if not self.client.folder_exists(nom):
            self.client.create_folder(nom)
        self.client.add_gmail_labels([uid], [nom])

    def creer_brouillon(self, mail, reponse):
        msg = EmailMessage()
        msg["From"] = self.email
        msg["To"] = mail["expediteur"]
        objet = mail["objet"]
        msg["Subject"] = objet if objet.lower().startswith("re:") else f"Re: {objet}"
        if mail["message_id"]:
            msg["In-Reply-To"] = mail["message_id"]
            msg["References"] = mail["message_id"]
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid()
        msg.set_content(reponse)
        self.client.append(self.dossier_brouillons, msg.as_bytes(), flags=[b"\\Draft"])

    def attendre_nouveaux(self, timeout=600):
        """IMAP IDLE : bloque jusqu'à l'arrivée d'un e-mail (ou timeout)."""
        self.client.idle()
        reponses = self.client.idle_check(timeout=timeout)
        self.client.idle_done()
        return any(len(r) > 1 and r[1] == b"EXISTS" for r in reponses)

    def fermer(self):
        try:
            self.client.logout()
        except Exception:
            pass