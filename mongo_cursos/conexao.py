import os
from pymongo import MongoClient


def obter_banco():
    uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    nome = os.getenv("MONGO_DB", "aprenda_mais")
    cliente = MongoClient(uri)
    return cliente[nome]
