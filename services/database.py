import os
import json
import sqlite3
from datetime import datetime
import config


def _defaut(fichier):
    with open(os.path.join(config.RACINE, "data", fichier), encoding="utf-8") as f:
        return f.read()


def _conn():
    c = sqlite3.connect(config.DB_PATH, timeout=10)
    c.row_factory = sqlite3.Row
    return c


def init():
    with _conn() as c:
        c.execute("PRAGMA journal_mode=WAL")  # lecture/écriture simultanées
        c.execute("""CREATE TABLE IF NOT EXISTS utilisateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL, mdp_chiffre TEXT NOT NULL,
            nom TEXT, actif INTEGER DEFAULT 1,
            whitelist TEXT, blacklist TEXT,
            dernier_uid INTEGER, date_inscription TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS emails (
            user_id INTEGER, uid INTEGER, date_traitement TEXT,
            expediteur TEXT, objet TEXT, categorie TEXT, priorite TEXT,
            confiance REAL, source TEXT, protege INTEGER,
            action TEXT, brouillon TEXT, raison TEXT,
            PRIMARY KEY (user_id, uid))""")
        c.execute("""CREATE TABLE IF NOT EXISTS taches (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
            jours INTEGER, simulation INTEGER, statut TEXT,
            total INTEGER DEFAULT 0, traites INTEGER DEFAULT 0,
            resultat TEXT, date_creation TEXT)""")


def _vers_dict(row):
    if row is None:
        return None
    u = dict(row)
    u["whitelist"] = json.loads(u["whitelist"])
    u["blacklist"] = json.loads(u["blacklist"])
    return u


# ---------- Utilisateurs ----------
def connecter_ou_inscrire(email, mdp_chiffre, nom):
    with _conn() as c:
        existe = c.execute("SELECT id FROM utilisateurs WHERE email=?", (email,)).fetchone()
        if existe:
            c.execute("UPDATE utilisateurs SET mdp_chiffre=? WHERE id=?", (mdp_chiffre, existe["id"]))
            return existe["id"]
        cur = c.execute("""INSERT INTO utilisateurs (email, mdp_chiffre, nom, actif, whitelist, blacklist, date_inscription)
                           VALUES (?,?,?,1,?,?,?)""",
                        (email, mdp_chiffre, nom, _defaut("whitelist.json"), _defaut("blacklist.json"),
                         datetime.now().isoformat(timespec="seconds")))
        return cur.lastrowid


def get_utilisateur(user_id):
    with _conn() as c:
        return _vers_dict(c.execute("SELECT * FROM utilisateurs WHERE id=?", (user_id,)).fetchone())


def utilisateurs_actifs():
    with _conn() as c:
        return [_vers_dict(r) for r in c.execute("SELECT * FROM utilisateurs WHERE actif=1")]


def maj_parametres(user_id, nom, actif, whitelist, blacklist):
    with _conn() as c:
        c.execute("UPDATE utilisateurs SET nom=?, actif=?, whitelist=?, blacklist=? WHERE id=?",
                  (nom, int(actif), json.dumps(whitelist, ensure_ascii=False),
                   json.dumps(blacklist, ensure_ascii=False), user_id))


def set_dernier_uid(user_id, uid):
    with _conn() as c:
        c.execute("UPDATE utilisateurs SET dernier_uid=? WHERE id=?", (uid, user_id))


# ---------- E-mails ----------
def deja_traite(user_id, uid):
    with _conn() as c:
        return c.execute("SELECT 1 FROM emails WHERE user_id=? AND uid=?", (user_id, uid)).fetchone() is not None


def enregistrer(user_id, mail, cl, action, brouillon):
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO emails VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            user_id, mail["uid"], datetime.now().isoformat(timespec="seconds"),
            mail["expediteur"], mail["objet"], cl["categorie"], cl["priorite"],
            cl["confiance"], cl["source"], int(cl["protege"]),
            action, brouillon, cl["raison"]))


# ---------- Tâches (nettoyage de l'historique) ----------
def creer_tache(user_id, jours, simulation):
    with _conn() as c:
        c.execute("INSERT INTO taches (user_id, jours, simulation, statut, date_creation) VALUES (?,?,?,?,?)",
                  (user_id, jours, int(simulation), "en_attente", datetime.now().isoformat(timespec="seconds")))


def taches_en_attente():
    with _conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM taches WHERE statut='en_attente'")]


def maj_tache(tache_id, **champs):
    cols = ", ".join(f"{k}=?" for k in champs)
    with _conn() as c:
        c.execute(f"UPDATE taches SET {cols} WHERE id=?", (*champs.values(), tache_id))


def derniere_tache(user_id):
    with _conn() as c:
        r = c.execute("SELECT * FROM taches WHERE user_id=? ORDER BY id DESC LIMIT 1", (user_id,)).fetchone()
        return dict(r) if r else None


def tache_active(user_id):
    with _conn() as c:
        return c.execute("SELECT 1 FROM taches WHERE user_id=? AND statut IN ('en_attente','en_cours')",
                         (user_id,)).fetchone() is not None


def reprendre_taches():
    """Au redémarrage : les tâches interrompues sont relancées."""
    with _conn() as c:
        c.execute("UPDATE taches SET statut='en_attente' WHERE statut='en_cours'")