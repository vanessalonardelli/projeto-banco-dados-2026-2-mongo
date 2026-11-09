import unittest
from datetime import date, datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

from oracledb import DatabaseError

from controller.controller_manutencao import Controller_Manutencao, ErroManutencao
from model.manutencoes import Manutencao
from tests.apoio import EquipamentoTeste


class TestController_Manutencao(unittest.TestCase):
    def setUp(self):
        self.conexao = MagicMock()
        self.cursor = self.conexao.cursor.return_value.__enter__.return_value
        self.cursor.rowcount = 1
        self.controller = Controller_Manutencao(SimpleNamespace(conn=self.conexao), EquipamentoTeste)

    def criar(self, **alteracoes):
        dados = dict(equipamento=EquipamentoTeste(3), data_manutencao=date(2026, 10, 25),
                     tipo_manutencao="Corretiva", status="Concluida",
                     descricao="Troca d'água :id", custo=Decimal("280.50"))
        dados.update(alteracoes)
        return Manutencao(**dados)

    def test_lista_vazia_e_busca_inexistente(self):
        self.cursor.fetchall.return_value = []
        self.assertEqual(self.controller.listar(), [])
        self.assertIsNone(self.controller.buscar_por_id(1))
        self.assertFalse(self.controller.existe(1))

    def test_hidratacao_com_associacao_date_e_decimal(self):
        self.cursor.fetchall.return_value = [
            (1, 3, datetime(2026, 10, 25), "Corretiva", "Concluida", "Revisão", 280.5)
        ]
        manutencao = self.controller.buscar_por_id(1)
        self.assertEqual(manutencao.get_id_equipamento(), 3)
        self.assertIs(type(manutencao.get_data_manutencao()), date)
        self.assertEqual(manutencao.get_custo(), Decimal("280.50"))

    def test_insercao_gera_pk_e_escapa_texto_no_sql(self):
        self.cursor.fetchall.return_value = [(3,)]
        self.cursor.fetchone.return_value = (17,)
        manutencao = self.criar()
        self.assertEqual(self.controller.inserir(manutencao), 17)
        self.assertEqual(manutencao.get_id_manutencao(), 17)
        sql = self.cursor.execute.call_args.args[0]
        self.assertIn("INSERT INTO manutencoes", sql)
        self.assertIn("Troca d''água :id", sql)
        self.assertIn("280.50", sql)
        self.conexao.commit.assert_called_once()
        self.conexao.close.assert_not_called()

    def test_insercao_com_fk_inexistente(self):
        self.cursor.fetchall.return_value = []
        with self.assertRaisesRegex(ValueError, "Equipamento não encontrado"):
            self.controller.inserir(self.criar())
        self.conexao.commit.assert_not_called()
        self.assertEqual(self.cursor.execute.call_count, 1)

    def test_insercao_nao_aceita_pk_manual_ou_equipamento_sem_id(self):
        for manutencao in (self.criar(id_manutencao=7),
                           self.criar(equipamento=EquipamentoTeste(None))):
            with self.subTest(manutencao=manutencao), self.assertRaises(ValueError):
                self.controller.inserir(manutencao)
        self.cursor.execute.assert_not_called()

    def test_atualizacao_inexistente(self):
        self.cursor.fetchall.return_value = []
        self.assertFalse(self.controller.atualizar(self.criar(id_manutencao=7)))
        self.conexao.commit.assert_not_called()
        self.assertEqual(self.cursor.execute.call_count, 1)

    def test_atualizacao_valida(self):
        self.cursor.fetchall.return_value = [(3,)]
        self.assertTrue(self.controller.atualizar(self.criar(id_manutencao=7)))
        sql = self.cursor.execute.call_args.args[0]
        self.assertIn("UPDATE manutencoes", sql)
        self.assertIn("WHERE id_manutencao = 7", sql)
        self.assertNotIn("SET id_manutencao", sql)
        self.conexao.commit.assert_called_once()

    def test_atualizacao_com_fk_inexistente(self):
        self.cursor.fetchall.side_effect = [[(7,)], []]
        with self.assertRaises(ValueError):
            self.controller.atualizar(self.criar(id_manutencao=7))
        self.conexao.commit.assert_not_called()

    def test_remocao_valida(self):
        self.cursor.fetchall.return_value = [(7,)]
        self.assertTrue(self.controller.remover(7))
        self.assertEqual(self.cursor.execute.call_args.args,
                         ("DELETE FROM manutencoes WHERE id_manutencao = 7",))
        self.conexao.commit.assert_called_once()

    def test_remocao_inexistente_nao_executa_delete(self):
        self.cursor.fetchall.return_value = []
        self.assertFalse(self.controller.remover(7))
        self.conexao.commit.assert_not_called()
        self.assertEqual(self.cursor.execute.call_count, 1)

    def test_rollback_na_insercao_e_id_nao_atribuido(self):
        self.cursor.fetchall.return_value = [(3,)]
        self.cursor.fetchone.return_value = (17,)
        self.cursor.execute.side_effect = [None, None, DatabaseError(SimpleNamespace(code=2291))]
        manutencao = self.criar()
        with self.assertRaisesRegex(ErroManutencao, "equipamento"):
            self.controller.inserir(manutencao)
        self.conexao.rollback.assert_called_once()
        self.conexao.commit.assert_not_called()
        self.assertIsNone(manutencao.get_id_manutencao())

    def test_rollback_na_atualizacao_e_remocao(self):
        for operacao in (lambda: self.controller.atualizar(self.criar(id_manutencao=7)),
                         lambda: self.controller.remover(7)):
            with self.subTest(operacao=operacao):
                self.cursor.fetchall.return_value = [(7,)]
                self.cursor.execute.side_effect = None
                def falhar_na_escrita(sql, *args):
                    if sql.strip().startswith(("UPDATE", "DELETE")):
                        raise DatabaseError(SimpleNamespace(code=2292))
                self.cursor.execute.side_effect = falhar_na_escrita
                self.conexao.reset_mock()
                with self.assertRaisesRegex(ErroManutencao, "dependências"):
                    operacao()
                self.conexao.rollback.assert_called_once()
                self.conexao.commit.assert_not_called()

    def test_erro_de_consulta_tem_mensagem_e_fecha_cursor(self):
        self.cursor.execute.side_effect = DatabaseError("falha de conexão")
        with self.assertRaises(ErroManutencao):
            self.controller.listar()
        self.conexao.cursor.return_value.__exit__.assert_called_once()

    def test_ids_invalidos_nao_chegam_ao_sql(self):
        for valor in (None, True, "1", -1, 0):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.controller.remover(valor)
        self.cursor.execute.assert_not_called()

    def test_interface_error_na_consulta_e_tratado(self):
        from oracledb import InterfaceError
        self.conexao.cursor.side_effect = InterfaceError("conexão encerrada")
        with self.assertRaisesRegex(ErroManutencao, "conexão"):
            self.controller.listar()

    def test_falha_no_rollback_nao_esconde_erro_original(self):
        from oracledb import InterfaceError
        self.cursor.fetchall.return_value = [(7,)]
        def falhar_delete(sql):
            if sql.startswith("DELETE"):
                raise DatabaseError(SimpleNamespace(code=2292))
        self.cursor.execute.side_effect = falhar_delete
        self.conexao.rollback.side_effect = InterfaceError("conexão encerrada")
        with self.assertRaisesRegex(ErroManutencao, "dependências"):
            self.controller.remover(7)
        self.conexao.rollback.assert_called_once()

    def test_carregador_incompativel_e_detectado(self):
        controller = Controller_Manutencao(SimpleNamespace(conn=self.conexao), lambda id_: EquipamentoTeste(99))
        with self.assertRaisesRegex(ValueError, "ID diferente"):
            controller.carregar_equipamento(1)


if __name__ == "__main__":
    unittest.main()
