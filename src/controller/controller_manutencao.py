"""CRUD de manutenções no MongoDB, preservando o contrato dos menus da C2."""

from contextlib import contextmanager
from datetime import datetime, time

from bson.decimal128 import Decimal128
from pymongo.errors import DuplicateKeyError, PyMongoError

from conexion.mongo_queries import MongoQueries
from controller.controller_equipamento import Controller_Equipamento
from model.manutencoes import Manutencao


class ErroManutencao(RuntimeError):
    """Erro de persistência apresentado de forma amigável pelos menus."""


class Controller_Manutencao:
    def __init__(self, mongo=None, buscar_equipamento=None):
        self.mongo = mongo
        self._buscar_equipamento = buscar_equipamento

    @contextmanager
    def _usar_mongo(self):
        mongo = self.mongo
        propria = mongo is None
        try:
            if propria:
                mongo = MongoQueries()
                mongo.connect()
            yield mongo
        except DuplicateKeyError as erro:
            raise ErroManutencao(
                "Já existe uma manutenção com esse ID. Tente novamente."
            ) from erro
        except PyMongoError as erro:
            raise ErroManutencao(
                "Não foi possível concluir a operação no MongoDB. "
                "Verifique a conexão e as credenciais locais."
            ) from erro
        finally:
            if propria and mongo is not None and hasattr(mongo, "mongo_client"):
                mongo.close()

    def _equipamento(self, mongo, id_equipamento):
        Manutencao.validar_id(id_equipamento, "ID do equipamento")
        if self._buscar_equipamento is None:
            equipamento = Controller_Equipamento().busca_equipamento(
                mongo, id_equipamento
            )
        else:
            equipamento = self._buscar_equipamento(id_equipamento)
        if equipamento is None:
            raise ValueError("Equipamento não encontrado. Cadastre-o antes da manutenção.")
        if equipamento.get_id_equipamento() != id_equipamento:
            raise ValueError("O carregador retornou um equipamento com ID diferente.")
        return equipamento

    def carregar_equipamento(self, id_equipamento):
        Manutencao.validar_id(id_equipamento, "ID do equipamento")
        with self._usar_mongo() as mongo:
            return self._equipamento(mongo, id_equipamento)

    def listar_equipamentos(self):
        with self._usar_mongo() as mongo:
            return Controller_Equipamento().listar_equipamentos(mongo)

    def _montar_modelo(self, mongo, documento):
        data = documento["data_manutencao"]
        if isinstance(data, datetime):
            data = data.date()
        custo = documento["custo"]
        if isinstance(custo, Decimal128):
            custo = custo.to_decimal()
        return Manutencao(
            equipamento=self._equipamento(mongo, int(documento["id_equipamento"])),
            data_manutencao=data,
            tipo_manutencao=documento["tipo_manutencao"],
            status=documento["status"],
            descricao=documento["descricao"],
            custo=custo,
            id_manutencao=int(documento["id_manutencao"]),
        )

    def existe(self, id_manutencao):
        Manutencao.validar_id(id_manutencao, "ID da manutenção")
        with self._usar_mongo() as mongo:
            return mongo.db["manutencoes"].find_one(
                {"id_manutencao": id_manutencao}, {"_id": 1}
            ) is not None

    def buscar_por_id(self, id_manutencao):
        Manutencao.validar_id(id_manutencao, "ID da manutenção")
        with self._usar_mongo() as mongo:
            documento = mongo.db["manutencoes"].find_one(
                {"id_manutencao": id_manutencao}
            )
            return self._montar_modelo(mongo, documento) if documento is not None else None

    def listar(self):
        with self._usar_mongo() as mongo:
            documentos = mongo.db["manutencoes"].find({}).sort("id_manutencao", 1)
            return [self._montar_modelo(mongo, doc) for doc in documentos]

    @staticmethod
    def _documento(manutencao):
        if not isinstance(manutencao, Manutencao):
            raise ValueError("Informe um objeto Manutencao.")
        Manutencao.validar_id(manutencao.get_id_equipamento(), "ID do equipamento")
        # BSON usa datetime; o modelo continua validando date e Decimal.
        # O custo numérico é compatível com a migração e com o $group do grupo.
        return {
            "id_equipamento": manutencao.get_id_equipamento(),
            "data_manutencao": datetime.combine(manutencao.get_data_manutencao(), time.min),
            "tipo_manutencao": manutencao.get_tipo_manutencao(),
            "status": manutencao.get_status(),
            "descricao": manutencao.get_descricao(),
            "custo": float(manutencao.get_custo()),
        }

    def inserir(self, manutencao):
        documento = self._documento(manutencao)
        if manutencao.get_id_manutencao() is not None:
            raise ValueError("A chave de uma nova manutenção deve ser None; a aplicação a gera.")
        with self._usar_mongo() as mongo:
            self._equipamento(mongo, documento["id_equipamento"])
            id_manutencao = mongo.proximo_id("manutencoes", "id_manutencao")
            documento["id_manutencao"] = id_manutencao
            mongo.db["manutencoes"].insert_one(documento)
        manutencao.set_id_manutencao(id_manutencao)
        return id_manutencao

    def atualizar(self, manutencao):
        documento = self._documento(manutencao)
        id_manutencao = manutencao.get_id_manutencao()
        Manutencao.validar_id(id_manutencao, "ID da manutenção")
        filtro = {"id_manutencao": id_manutencao}
        with self._usar_mongo() as mongo:
            if mongo.db["manutencoes"].find_one(filtro, {"_id": 1}) is None:
                return False
            self._equipamento(mongo, documento["id_equipamento"])
            resultado = mongo.db["manutencoes"].update_one(filtro, {"$set": documento})
            # Manter os mesmos valores também é uma atualização válida.
            return resultado.matched_count > 0

    def remover(self, id_manutencao):
        Manutencao.validar_id(id_manutencao, "ID da manutenção")
        with self._usar_mongo() as mongo:
            return mongo.db["manutencoes"].delete_one(
                {"id_manutencao": id_manutencao}
            ).deleted_count > 0

    def _executar_tela(self, operacao):
        anterior = self.mongo
        with self._usar_mongo() as mongo:
            self.mongo = mongo
            try:
                return operacao(self)
            finally:
                self.mongo = anterior

    def inserir_manutencao(self):
        from view.menu_manutencoes import inserir_manutencao
        return self._executar_tela(inserir_manutencao)

    def atualizar_manutencao(self):
        from view.menu_manutencoes import atualizar_manutencao
        return self._executar_tela(atualizar_manutencao)

    def excluir_manutencao(self):
        from view.menu_manutencoes import excluir_manutencao
        return self._executar_tela(excluir_manutencao)
