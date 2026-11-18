import unittest
from datetime import date, datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

from bson import BSON
from bson.decimal128 import Decimal128
from pymongo.errors import DuplicateKeyError, ServerSelectionTimeoutError

from controller.controller_manutencao import Controller_Manutencao, ErroManutencao
from model.manutencoes import Manutencao
from tests.apoio import EquipamentoTeste


class TestControllerManutencaoMongo(unittest.TestCase):
    def setUp(self):
        self.colecao = MagicMock()
        self.mongo = SimpleNamespace(db={"manutencoes": self.colecao},
                                     proximo_id=Mock(return_value=17))
        self.buscar = Mock(side_effect=EquipamentoTeste)
        self.controller = Controller_Manutencao(self.mongo, self.buscar)

    def criar(self, **alteracoes):
        dados = dict(equipamento=EquipamentoTeste(3), data_manutencao=date(2026, 10, 25),
                     tipo_manutencao="Corretiva", status="Concluida",
                     descricao="Troca d'água :id", custo=Decimal("280.50"))
        dados.update(alteracoes)
        return Manutencao(**dados)

    def documento(self):
        return dict(id_manutencao=7, id_equipamento=3,
                    data_manutencao=datetime(2026, 10, 25), tipo_manutencao="Corretiva",
                    status="Concluida", descricao="Revisão", custo=280.50)

    def test_lista_vazia_e_busca_inexistente(self):
        self.colecao.find.return_value.sort.return_value = []
        self.colecao.find_one.return_value = None
        self.assertEqual(self.controller.listar(), [])
        self.assertIsNone(self.controller.buscar_por_id(1))
        self.assertFalse(self.controller.existe(1))

    def test_hidratacao_preserva_modelo_data_custo_e_associacao(self):
        self.colecao.find_one.return_value = self.documento()
        obj = self.controller.buscar_por_id(7)
        self.assertEqual(obj.get_id_equipamento(), 3)
        self.assertIs(type(obj.get_data_manutencao()), date)
        self.assertEqual(obj.get_custo(), Decimal("280.50"))

    def test_aceita_decimal128_na_leitura(self):
        doc = self.documento()
        doc["custo"] = Decimal128("280.50")
        self.colecao.find_one.return_value = doc
        self.assertEqual(self.controller.buscar_por_id(7).get_custo(), Decimal("280.50"))

    def test_insercao_gera_id_e_documento_bson_sem_escape_sql(self):
        obj = self.criar()
        self.assertEqual(self.controller.inserir(obj), 17)
        self.assertEqual(obj.get_id_manutencao(), 17)
        doc = self.colecao.insert_one.call_args.args[0]
        BSON.encode(doc)
        self.assertEqual(doc["descricao"], "Troca d'água :id")
        self.assertIs(type(doc["data_manutencao"]), datetime)
        self.assertIs(type(doc["custo"]), float)
        self.buscar.assert_called_once_with(3)

    def test_equipamento_inexistente_impede_insercao(self):
        self.buscar.side_effect = None
        self.buscar.return_value = None
        with self.assertRaisesRegex(ValueError, "Equipamento não encontrado"):
            self.controller.inserir(self.criar())
        self.colecao.insert_one.assert_not_called()

    def test_insercao_rejeita_pk_manual(self):
        with self.assertRaises(ValueError):
            self.controller.inserir(self.criar(id_manutencao=7))
        self.colecao.insert_one.assert_not_called()

    def test_atualizacao_inexistente(self):
        self.colecao.find_one.return_value = None
        self.assertFalse(self.controller.atualizar(self.criar(id_manutencao=7)))
        self.colecao.update_one.assert_not_called()

    def test_atualizacao_preserva_pk_e_aceita_valores_inalterados(self):
        self.colecao.find_one.return_value = self.documento()
        self.colecao.update_one.return_value = SimpleNamespace(matched_count=1, modified_count=0)
        self.assertTrue(self.controller.atualizar(self.criar(id_manutencao=7)))
        filtro, alteracoes = self.colecao.update_one.call_args.args
        self.assertEqual(filtro, {"id_manutencao": 7})
        self.assertNotIn("id_manutencao", alteracoes["$set"])

    def test_atualizacao_com_equipamento_inexistente_nao_grava(self):
        self.buscar.side_effect = None
        self.buscar.return_value = None
        with self.assertRaises(ValueError):
            self.controller.atualizar(self.criar(id_manutencao=7))
        self.colecao.update_one.assert_not_called()

    def test_remocao_inexistente_e_confirmada(self):
        for total in (0, 1):
            self.colecao.delete_one.return_value = SimpleNamespace(deleted_count=total)
            self.assertEqual(self.controller.remover(7), bool(total))

    def test_ids_invalidos_nao_chegam_ao_banco(self):
        for valor in (None, True, "1", -1, 0):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.controller.remover(valor)
        self.colecao.delete_one.assert_not_called()

    def test_duplicidade_nao_atribui_id_ao_modelo(self):
        self.colecao.insert_one.side_effect = DuplicateKeyError("teste")
        obj = self.criar()
        with self.assertRaisesRegex(ErroManutencao, "Já existe"):
            self.controller.inserir(obj)
        self.assertIsNone(obj.get_id_manutencao())

    def test_erro_de_conexao_nao_expoe_mensagem_tecnica(self):
        self.colecao.find_one.side_effect = ServerSelectionTimeoutError("segredo fictício")
        with self.assertRaisesRegex(ErroManutencao, "MongoDB") as erro:
            self.controller.existe(7)
        self.assertNotIn("segredo", str(erro.exception))

    def test_carregador_incompativel_e_detectado(self):
        self.buscar.side_effect = lambda id_: EquipamentoTeste(99)
        with self.assertRaisesRegex(ValueError, "ID diferente"):
            self.controller.carregar_equipamento(1)

    def test_conexao_propria_fecha_apos_sucesso_e_erro(self):
        for erro in (None, ServerSelectionTimeoutError("teste")):
            with self.subTest(erro=erro), patch("controller.controller_manutencao.MongoQueries") as factory:
                mongo = factory.return_value
                mongo.db["manutencoes"].delete_one.return_value = SimpleNamespace(deleted_count=1)
                mongo.db["manutencoes"].delete_one.side_effect = erro
                controller = Controller_Manutencao()
                if erro:
                    with self.assertRaises(ErroManutencao):
                        controller.remover(7)
                else:
                    controller.remover(7)
                mongo.close.assert_called_once()

    def test_tela_reutiliza_conexao_e_fecha_ao_sair(self):
        with patch("controller.controller_manutencao.MongoQueries") as factory:
            controller = Controller_Manutencao()
            with patch("view.menu_manutencoes.inserir_manutencao", side_effect=ValueError("teste")):
                with self.assertRaises(ValueError):
                    controller.inserir_manutencao()
            self.assertIsNone(controller.mongo)
            factory.return_value.close.assert_called_once()

