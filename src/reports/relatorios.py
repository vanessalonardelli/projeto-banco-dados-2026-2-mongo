import pandas as pd

from conexion.mongo_queries import MongoQueries


class Relatorio:
    def __init__(self):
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
        # INNER JOIN da C2: cada manutenção precisa de equipamento e fornecedor.
        pipeline = [
            {"$lookup": {"from": "equipamentos", "localField": "id_equipamento",
                         "foreignField": "id_equipamento", "as": "equipamento"}},
            {"$unwind": "$equipamento"},
            {"$lookup": {"from": "fornecedores", "localField": "equipamento.id_fornecedor",
                         "foreignField": "id_fornecedor", "as": "fornecedor"}},
            {"$unwind": "$fornecedor"},
            {"$sort": {"data_manutencao": 1, "id_manutencao": 1}},
            {"$project": {
                "_id": 0, "id_manutencao": 1, "id_equipamento": 1,
                "equipamento": "$equipamento.nome", "modelo": "$equipamento.modelo",
                "numero_serie": "$equipamento.numero_serie",
                "id_fornecedor": "$fornecedor.id_fornecedor",
                "fornecedor": "$fornecedor.nome", "data_manutencao": 1,
                "tipo_manutencao": 1, "status": 1, "descricao": 1, "custo": 1,
            }},
        ]
        mongo = MongoQueries()
        mongo.connect()
        try:
            documentos = list(mongo.db["manutencoes"].aggregate(pipeline))
        finally:
            mongo.close()
        colunas = ["id_manutencao", "id_equipamento", "equipamento", "modelo",
                   "numero_serie", "id_fornecedor", "fornecedor", "data_manutencao",
                   "tipo_manutencao", "status", "descricao", "custo"]
        dados = pd.DataFrame(documentos, columns=colunas)
        exibicao = dados.copy()
        if not exibicao.empty:
            exibicao["data_manutencao"] = pd.to_datetime(
                exibicao["data_manutencao"]
            ).dt.strftime("%d/%m/%Y")
            exibicao["custo"] = exibicao["custo"].map(lambda valor: f"{valor:.2f}")
        print("Manutenções com Equipamento e Fornecedor")
        print(exibicao.to_string(index=False) if not exibicao.empty else "Nenhum registro para exibir.")
        input("Pressione Enter para voltar aos relatórios.")
        return dados
