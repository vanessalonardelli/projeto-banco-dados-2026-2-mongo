###########################################################################
# Conexão com o MongoDB, baseada no exemplo do professor (example_crud_mongo).
# Ajustes: lê as credenciais do .env (ou de variáveis de ambiente) e
# gera o próximo ID numérico das coleções, já que o MongoDB não tem sequence.
###########################################################################
import os
from pathlib import Path
from urllib.parse import quote_plus

import pymongo


def ler_env() -> dict:
    # Lê o arquivo .env da raiz do projeto e devolve os valores num dicionário
    config = {}
    arquivo = Path(__file__).resolve().parents[2] / ".env"
    if arquivo.exists():
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            linha = linha.strip()
            if linha and not linha.startswith("#") and "=" in linha:
                chave, valor = linha.split("=", 1)
                config[chave.strip()] = valor.strip()
    return config


class MongoQueries:
    def __init__(self):
        config = ler_env()
        # Variáveis de ambiente têm prioridade sobre o .env
        self.user = os.environ.get("MONGO_USER", config.get("MONGO_USER"))
        self.passwd = os.environ.get("MONGO_PASSWORD", config.get("MONGO_PASSWORD"))
        self.host = os.environ.get("MONGO_HOST", config.get("MONGO_HOST", "localhost"))
        self.port = int(os.environ.get("MONGO_PORT", config.get("MONGO_PORT", "27017")))
        self.database = os.environ.get("MONGO_DB", config.get("MONGO_DB", "manutencao_equipamentos"))

        if not self.user or not self.passwd:
            raise RuntimeError("Configure MONGO_USER e MONGO_PASSWORD no ambiente ou no .env local.")

    def __del__(self):
        if hasattr(self, "mongo_client"):
            self.close()

    def connect(self):
        # Cria a conexão e seleciona o banco do projeto
        self.mongo_client = pymongo.MongoClient(
            f"mongodb://{quote_plus(self.user)}:{quote_plus(self.passwd)}@{self.host}:{self.port}/",
            serverSelectionTimeoutMS=5000
        )
        self.db = self.mongo_client[self.database]

    def close(self):
        # Encerra a conexão com o MongoDB
        self.mongo_client.close()

    def proximo_id(self, colecao: str, campo: str) -> int:
        # Busca o maior valor do campo na coleção e devolve o próximo número
        ultimo = self.db[colecao].find_one(sort=[(campo, pymongo.DESCENDING)], projection={campo: 1})
        if ultimo is None:
            return 1
        return int(ultimo[campo]) + 1