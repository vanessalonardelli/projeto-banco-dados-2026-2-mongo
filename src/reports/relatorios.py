from pathlib import Path

import pandas as pd

from conexion.mongo_queries import MongoQueries
from conexion.oracle_queries import OracleQueries


class Relatorio:
    def __init__(self):
        pasta_sql = Path(__file__).resolve().parents[1] / "sql"
        self.query_relatorio_manutencoes = (
            pasta_sql / "relatorio_manutencoes.sql"
        ).read_text().strip().removesuffix(";")

        # No MongoDB a consulta fica no código: o pipeline de agregação abaixo
        # equivale ao LEFT JOIN + GROUP BY da C2
        self.pipeline_custo_por_equipamento = [
            # Junta cada equipamento com as suas manutenções
            {"$lookup": {
                "from": "manutencoes",
                "localField": "id_equipamento",
                "foreignField": "id_equipamento",
                "as": "manutencao"
            }},
            # Um documento por manutenção, mantendo equipamentos sem manutenção
            {"$unwind": {
                "path": "$manutencao",
                "preserveNullAndEmptyArrays": True
            }},
            # $group faz o papel do GROUP BY: conta e soma por equipamento
            {"$group": {
                "_id": {
                    "id_equipamento": "$id_equipamento",
                    "equipamento": "$nome"
                },
                "quantidade_manutencoes": {
                    "$sum": {"$cond": [{"$ifNull": ["$manutencao", False]}, 1, 0]}
                },
                "custo_total": {"$sum": "$manutencao.custo"}
            }},
            {"$project": {
                "_id": 0,
                "id_equipamento": "$_id.id_equipamento",
                "equipamento": "$_id.equipamento",
                "quantidade_manutencoes": 1,
                "custo_total": 1
            }},
            {"$sort": {"equipamento": 1}}
        ]

    def _exibir(self, query, titulo):
        with OracleQueries() as oracle:
            dados = oracle.sqlToDataFrame(query)
        print(titulo)
        print(dados.to_string(index=False) if not dados.empty else "Nenhum registro para exibir.")
        input("Pressione Enter para voltar aos relatórios.")
        return dados

    def get_relatorio_custo_por_equipamento(self):
        # Cria uma conexão com o MongoDB e executa a agregação
        mongo = MongoQueries()
        mongo.connect()
        try:
            documentos = list(mongo.db["equipamentos"].aggregate(
                self.pipeline_custo_por_equipamento
            ))
        finally:
            mongo.close()

        dados = pd.DataFrame(
            documentos,
            columns=["id_equipamento", "equipamento",
                     "quantidade_manutencoes", "custo_total"]
        )
        dados["custo_total"] = dados["custo_total"].round(2)

        print("Custo Total de Manutenções por Equipamento")
        print(dados.to_string(index=False) if not dados.empty else "Nenhum registro para exibir.")
        input("Pressione Enter para voltar aos relatórios.")
        return dados

    def get_relatorio_manutencoes(self):
        return self._exibir(self.query_relatorio_manutencoes,
                            "Manutenções com Equipamento e Fornecedor")
