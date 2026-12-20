import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")

IMAP_SERVER = "imap.gmail.com"
GROQ_MODEL = "openai/gpt-oss-20b"
GROQ_MODEL_REDACTION = "openai/gpt-oss-120b"
OLLAMA_MODEL = "qwen2.5:3b"

SEUIL_CONFIANCE = 0.9
RACINE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(RACINE, "data", "mailmind.db")

CATEGORIES = ["Important", "Etudes", "Personnel", "Factures",
              "Newsletter", "Promo", "Spam", "Autre"]