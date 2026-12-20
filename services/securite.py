from cryptography.fernet import Fernet
import config

_f = Fernet(config.SECRET_KEY.encode())

def chiffrer(texte):
    return _f.encrypt(texte.encode()).decode()

def dechiffrer(texte):
    return _f.decrypt(texte.encode()).decode()