import json
import re
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import config

_groq = ChatGroq(model=config.GROQ_MODEL, api_key=config.GROQ_API_KEY, temperature=0)

# Ollama en secours (optionnel, on l'installera plus tard)
try:
    from langchain_ollama import ChatOllama
    _ollama = ChatOllama(model=config.OLLAMA_MODEL, temperature=0)
except ImportError:
    _ollama = None


_modeles = {}

def demander(systeme, utilisateur, modele=None):
    messages = [SystemMessage(content=systeme), HumanMessage(content=utilisateur)]
    try:
        if modele:
            if modele not in _modeles:
                _modeles[modele] = ChatGroq(model=modele, api_key=config.GROQ_API_KEY, temperature=0.4)
            return _modeles[modele].invoke(messages).content
        return _groq.invoke(messages).content
    except Exception as e:
        print(f"⚠️ Groq indisponible ({e.__class__.__name__})")
        if _ollama is None:
            raise
        print("→ passage à Ollama")
        return _ollama.invoke(messages).content


def demander_json(systeme, utilisateur):
    texte = demander(systeme, utilisateur)
    match = re.search(r"\{.*\}", texte, re.DOTALL)
    if not match:
        raise ValueError(f"Pas de JSON dans la réponse : {texte[:200]}")
    return json.loads(match.group())