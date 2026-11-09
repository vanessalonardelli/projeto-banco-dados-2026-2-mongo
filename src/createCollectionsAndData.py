# Script de migração: Oracle (projeto da C2) -> MongoDB (projeto da C3)
# Baseado no createCollectionsAndData.py do exemplo do professor.
import logging

import numpy as np
import pandas as pd

from conexion.mongo_queries import MongoQueries
from conexion.oracle_queries import OracleQueries

# Mesmos nomes das tabelas da C2, na ordem pai -> filho
LIST_OF_COLLECTIONS = ["fornecedores", "equipamentos", "manutencoes"]

# Índices únicos: substituem a PK e as restrições UNIQUE do Oracle
UNIQUE_INDEXES = {
    "fornecedores": ["id_fornecedor", "cnpj"],
    "equipamentos": ["id_equipamento", "numero_serie"],
    "manutencoes": ["id_manutencao"],
}

logger = logging.getLogger(name="Migracao_Oracle_MongoDB")
logger.setLevel(level=logging.WARNING)
mongo = MongoQueries()


def createCollections(drop_if_exists: bool = False):
    """
    Cria as coleções no MongoDB.
    Se a coleção já existir e drop_if_exists for True, apaga e cria de novo.
    """
    mongo.connect()
    existing_collections = mongo.db.list_collection_names()
    for collection in LIST_OF_COLLECTIONS:
        if collection in existing_collections:
            if drop_if_exists:
                mongo.db.drop_collection(collection)
                logger.warning(f"{collection} apagada!")
                mongo.db.create_collection(collection)
                logger.warning(f"{collection} criada!")
        else:
            mongo.db.create_collection(collection)
            logger.warning(f"{collection} criada!")
    mongo.close()


def converter_valor(valor):
    # Converte tipos do pandas/numpy para tipos que o MongoDB aceita
    if valor is None:
        return None
    if isinstance(valor, pd.Timestamp):
        return None if pd.isna(valor) else valor.to_pydatetime()
    if isinstance(valor, np.generic):
        return valor.item()
    return valor


def insert_many(data: list, collection: str):
    mongo.connect()
    if data:
        mongo.db[collection].insert_many(data)
    mongo.close()


def extract_and_insert():
    oracle = OracleQueries()
    oracle.connect()
    sql = "select * from labdatabase.{table}"
    for collection in LIST_OF_COLLECTIONS:
        df = oracle.sqlToDataFrame(sql.format(table=collection))
        logger.warning(f"dados lidos do Oracle: labdatabase.{collection} ({len(df)} registros)")
        # Cada linha da tabela vira um documento (dicionário campo: valor)
        documentos = [
            {campo: converter_valor(valor) for campo, valor in registro.items()}
            for registro in df.to_dict(orient="records")
        ]
        insert_many(data=documentos, collection=collection)
        logger.warning(f"{len(documentos)} documentos gravados na coleção {collection}")


def createIndexes():
    # Impede IDs, CNPJ e número de série repetidos
    mongo.connect()
    for collection, campos in UNIQUE_INDEXES.items():
        for campo in campos:
            mongo.db[collection].create_index(campo, unique=True)
            logger.warning(f"índice único criado: {collection}.{campo}")
    mongo.close()


if __name__ == "__main__":
    logging.warning("Início da migração")
    createCollections(drop_if_exists=True)
    extract_and_insert()
    createIndexes()
    logging.warning("Fim da migração")