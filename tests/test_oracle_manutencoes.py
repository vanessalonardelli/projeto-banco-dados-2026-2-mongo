"""Integração real, opt-in, somente no Oracle local exclusivo dos testes."""

import os
import unittest
from datetime import date
from decimal import Decimal
from uuid import uuid4
from unittest.mock import Mock

import oracledb

from controller.controller_manutencao import Controller_Manutencao, ErroManutencao
from model.manutencoes import Manutencao
from view.menu_manutencoes import executar_menu
from tests.apoio import EquipamentoTeste
from conexion.oracle_queries import OracleQueries
from controller.controller_equipamento import Controller_Equipamento
from model.equipamentos import Equipamento
from model.fornecedores import Fornecedor
from tests.oracle_ambiente import RAIZ, obter_conexao_teste


@unittest.skipUnless(os.environ.get("FAESA_ORACLE_TESTS") == "1",
                     "Integração Oracle desativada; use FAESA_ORACLE_TESTS=1.")
class TestOracleManutencoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conexao = obter_conexao_teste()
        cls.oracle = OracleQueries(can_write=True)
        cls.oracle.conn = cls.conexao
        cls.oracle.cur = cls.conexao.cursor()
        cls.addClassCleanup(cls.oracle.close)
        cls.observador = obter_conexao_teste()
        cls.addClassCleanup(cls.observador.close)
        cls.nome_fornecedor = "Fornecedor C2 " + uuid4().hex[:8]
        with cls.conexao.cursor() as cursor:
            cursor.execute("SELECT seq_fornecedores.NEXTVAL FROM dual")
            cls.id_fornecedor = int(cursor.fetchone()[0])
            cursor.execute("""
                INSERT INTO fornecedores (id_fornecedor, nome, cnpj, telefone, email)
                VALUES (:id, :nome, :cnpj, :telefone, :email)
            """, {"id": cls.id_fornecedor, "nome": cls.nome_fornecedor,
                  "cnpj": str(uuid4().int % (10 ** 14)).zfill(14),
                  "telefone": "27999990000", "email": "teste@example.invalid"})
            cls.equipamentos = []
            for sufixo in ("A", "B"):
                cursor.execute("SELECT seq_equipamentos.NEXTVAL FROM dual")
                id_equipamento = int(cursor.fetchone()[0])
                cursor.execute("""
                    INSERT INTO equipamentos
                        (id_equipamento, id_fornecedor, nome, modelo, numero_serie, data_aquisicao)
                    VALUES (:id, :fornecedor, :nome, :modelo, :serie, :data)
                """, {"id": id_equipamento, "fornecedor": cls.id_fornecedor,
                      "nome": "Equipamento C2 " + sufixo, "modelo": "Modelo teste",
                      "serie": uuid4().hex, "data": date(2026, 10, 1)})
                cls.equipamentos.append(id_equipamento)
        cls.conexao.commit()
        cls.addClassCleanup(cls.remover_pais_criados)

    @classmethod
    def remover_pais_criados(cls):
        # Somente os IDs que esta classe acabou de inserir; nenhuma limpeza global.
        cls.conexao.rollback()
        with cls.conexao.cursor() as cursor:
            for id_equipamento in cls.equipamentos:
                cursor.execute("DELETE FROM equipamentos WHERE id_equipamento = :id",
                               {"id": id_equipamento})
            cursor.execute("DELETE FROM fornecedores WHERE id_fornecedor = :id",
                           {"id": cls.id_fornecedor})
        cls.conexao.commit()

    def setUp(self):
        self.ids_criados = []
        self.controller = Controller_Manutencao(self.oracle)
        self.addCleanup(self.limpar_manutencoes_criadas)

    def limpar_manutencoes_criadas(self):
        self.conexao.rollback()
        with self.conexao.cursor() as cursor:
            for id_manutencao in self.ids_criados:
                cursor.execute("DELETE FROM manutencoes WHERE id_manutencao = :id",
                               {"id": id_manutencao})
        self.conexao.commit()

    def nova(self, **alteracoes):
        dados = dict(equipamento=Controller_Equipamento().busca_equipamento(self.oracle, self.equipamentos[0]),
                     data_manutencao=date(2026, 10, 25), tipo_manutencao="Preventiva",
                     status="Agendada", descricao="Revisão C2", custo=Decimal("280.50"))
        dados.update(alteracoes)
        return Manutencao(**dados)

    def inserir(self, **alteracoes):
        manutencao = self.nova(**alteracoes)
        self.ids_criados.append(self.controller.inserir(manutencao))
        return manutencao

    def test_lista_vazia(self):
        self.assertEqual(self.controller.listar(), [])

    def test_ciclo_crud_com_commit_visivel_em_outra_conexao(self):
        descricao = "Troca d'água :id'); DELETE FROM manutencoes; --"
        manutencao = self.inserir(descricao=descricao)
        id_manutencao = manutencao.get_id_manutencao()
        self.assertTrue(self.controller.existe(id_manutencao))
        consultada = self.controller.buscar_por_id(id_manutencao)
        self.assertIsInstance(consultada.get_equipamento(), Equipamento)
        self.assertIsInstance(consultada.get_equipamento().get_fornecedor(), Fornecedor)
        self.assertEqual(consultada.get_descricao(), descricao)
        self.assertEqual(consultada.get_custo(), Decimal("280.50"))
        with self.observador.cursor() as cursor:
            cursor.execute("SELECT descricao FROM manutencoes WHERE id_manutencao = :id",
                           {"id": id_manutencao})
            self.assertEqual(cursor.fetchone()[0], descricao)
        manutencao.set_equipamento(EquipamentoTeste(self.equipamentos[1]))
        manutencao.set_status("Concluida")
        manutencao.set_custo("420.01")
        self.assertTrue(self.controller.atualizar(manutencao))
        with self.observador.cursor() as cursor:
            cursor.execute("SELECT id_equipamento, status, custo FROM manutencoes WHERE id_manutencao = :id",
                           {"id": id_manutencao})
            equipamento, status, custo = cursor.fetchone()
            self.assertEqual(equipamento, self.equipamentos[1])
            self.assertEqual(status, "Concluida")
            self.assertEqual(Decimal(str(custo)), Decimal("420.01"))
        self.assertTrue(self.controller.remover(id_manutencao))
        self.assertIsNone(self.controller.buscar_por_id(id_manutencao))
        with self.observador.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM manutencoes WHERE id_manutencao = :id",
                           {"id": id_manutencao})
            self.assertEqual(cursor.fetchone()[0], 0)

    def test_sequencia_gera_ids_distintos(self):
        primeiro = self.inserir()
        segundo = self.inserir()
        self.assertNotEqual(primeiro.get_id_manutencao(), segundo.get_id_manutencao())

    def test_insercao_com_fk_invalida(self):
        manutencao = self.nova(equipamento=EquipamentoTeste(999999999))
        with self.assertRaisesRegex(ValueError, "Equipamento não encontrado"):
            self.controller.inserir(manutencao)
        self.assertIsNone(manutencao.get_id_manutencao())
        self.assertEqual(self.controller.listar(), [])

    def test_constraint_fk_no_oracle(self):
        with self.assertRaises(oracledb.DatabaseError) as resultado:
            with self.conexao.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO manutencoes
                        (id_manutencao, id_equipamento, data_manutencao, tipo_manutencao, status, descricao, custo)
                    VALUES (seq_manutencoes.NEXTVAL, :equipamento, :data, :tipo, :status, :descricao, :custo)
                """, {"equipamento": 999999999, "data": date(2026, 10, 25),
                      "tipo": "Preventiva", "status": "Agendada", "descricao": "Teste FK", "custo": 1})
        self.assertEqual(resultado.exception.args[0].code, 2291)
        self.conexao.rollback()

    def test_atualizacao_e_remocao_inexistentes(self):
        self.assertFalse(self.controller.atualizar(self.nova(id_manutencao=999999999)))
        self.assertFalse(self.controller.remover(999999999))
        self.assertIsNone(self.controller.buscar_por_id(999999999))

    def test_atualizacao_com_fk_invalida_preserva_registro(self):
        manutencao = self.inserir()
        manutencao.set_equipamento(EquipamentoTeste(999999999))
        with self.assertRaises(ValueError):
            self.controller.atualizar(manutencao)
        consultada = self.controller.buscar_por_id(manutencao.get_id_manutencao())
        self.assertEqual(consultada.get_id_equipamento(), self.equipamentos[0])

    def test_centavos_limites_e_data_bissexta(self):
        for custo in ("0.01", "9999999.99", "-9999999.99"):
            with self.subTest(custo=custo):
                manutencao = self.inserir(custo=custo, data_manutencao=date(2024, 2, 29))
                consultada = self.controller.buscar_por_id(manutencao.get_id_manutencao())
                self.assertEqual(consultada.get_custo(), Decimal(custo))
                self.assertEqual(consultada.get_data_manutencao(), date(2024, 2, 29))

    def test_relatorio_join_com_equipamento_e_fornecedor(self):
        primeira = self.inserir()
        segunda = self.inserir(equipamento=EquipamentoTeste(self.equipamentos[1]))
        sql = (RAIZ / "sql/relatorio_manutencoes.sql").read_text().strip().removesuffix(";")
        with self.conexao.cursor() as cursor:
            cursor.execute(sql)
            colunas = [coluna[0] for coluna in cursor.description]
            linhas = [dict(zip(colunas, linha)) for linha in cursor.fetchall()]
        self.assertEqual([linha["ID_MANUTENCAO"] for linha in linhas],
                         [primeira.get_id_manutencao(), segunda.get_id_manutencao()])
        self.assertEqual([linha["EQUIPAMENTO"] for linha in linhas],
                         ["Equipamento C2 A", "Equipamento C2 B"])
        self.assertTrue(all(linha["FORNECEDOR"] == self.nome_fornecedor for linha in linhas))

    def test_oracle_impede_exclusao_de_equipamento_com_manutencao(self):
        self.inserir()
        with self.assertRaises(oracledb.DatabaseError) as resultado:
            with self.conexao.cursor() as cursor:
                cursor.execute("DELETE FROM equipamentos WHERE id_equipamento = :id",
                               {"id": self.equipamentos[0]})
        self.assertEqual(resultado.exception.args[0].code, 2292)
        self.conexao.rollback()

    def test_rollback_real_apos_erro_controlado(self):
        manutencao_existente = self.inserir()
        # Trigger exclusivo deste teste provoca uma falha real, sem mudar o SQL da Vanessa.
        trigger_criado = False
        try:
            with self.conexao.cursor() as cursor:
                cursor.execute("""
                    CREATE TRIGGER c2_lucas_falha_teste
                    BEFORE INSERT ON manutencoes FOR EACH ROW
                    WHEN (NEW.descricao = 'FALHA_C2_LUCAS')
                    BEGIN
                        raise_application_error(-20001, 'Falha controlada do teste C2');
                    END;
                """)
                trigger_criado = True
                cursor.execute("UPDATE manutencoes SET status = :status WHERE id_manutencao = :id",
                               {"status": "Pendente", "id": manutencao_existente.get_id_manutencao()})
            nova = self.nova(descricao="FALHA_C2_LUCAS")
            with self.assertRaises(ErroManutencao):
                self.controller.inserir(nova)
            self.assertIsNone(nova.get_id_manutencao())
            # Confirma que o rollback reverteu também a alteração não confirmada.
            atual = self.controller.buscar_por_id(manutencao_existente.get_id_manutencao())
            self.assertEqual(atual.get_status(), "Agendada")
            self.assertEqual(len(self.controller.listar()), 1)
        finally:
            self.conexao.rollback()
            if trigger_criado:
                with self.conexao.cursor() as cursor:
                    cursor.execute("DROP TRIGGER c2_lucas_falha_teste")
        self.inserir(descricao="Conexão funciona após o rollback")

    def test_menu_exclusao_cancelada_e_confirmada_no_oracle(self):
        manutencao = self.inserir()
        id_manutencao = manutencao.get_id_manutencao()
        executar_menu(self.controller, Mock(side_effect=["4", str(id_manutencao), "n", "0"]), lambda texto: None)
        self.assertTrue(self.controller.existe(id_manutencao))
        executar_menu(self.controller, Mock(side_effect=["4", str(id_manutencao), "s", "0"]), lambda texto: None)
        self.assertFalse(self.controller.existe(id_manutencao))


if __name__ == "__main__":
    unittest.main()
