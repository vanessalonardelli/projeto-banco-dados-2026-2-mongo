"""Integração optativa em um banco MongoDB temporário e exclusivo."""
from contextlib import redirect_stdout
from datetime import date, datetime
from decimal import Decimal
import io
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from conexion.mongo_queries import MongoQueries
from controller.controller_manutencao import Controller_Manutencao
from model.manutencoes import Manutencao
from reports.relatorios import Relatorio
from scripts.preparar_c3 import preparar


@unittest.skipUnless(os.environ.get('FAESA_MONGO_TESTS') == '1', 'Integração MongoDB optativa')
class MongoIntegracaoTest(unittest.TestCase):
    def setUp(self):
        from pymongo import MongoClient
        uri = os.environ.get('FAESA_MONGO_URI')
        if uri:
            self.cliente = MongoClient(uri, serverSelectionTimeoutMS=5000)
        else:
            # Mantém o proprietário vivo: MongoQueries.__del__ fecha o cliente.
            self.conexao = MongoQueries()
            self.conexao.connect()
            self.cliente = self.conexao.mongo_client
        self.cliente.admin.command('ping')
        self.nome = 'lucas_c3_test_' + uuid4().hex
        self.db = self.cliente[self.nome]
        self.addCleanup(self.cliente.close)
        self.addCleanup(self.cliente.drop_database, self.nome)
        self.mongo = SimpleNamespace(db=self.db, mongo_client=self.cliente,
                                    connect=lambda: None, close=lambda: None)
        self.mongo.proximo_id = lambda c, f: MongoQueries.proximo_id(self.mongo, c, f)
        self.db.fornecedores.insert_one(dict(id_fornecedor=1, nome='Fornecedor teste',
            cnpj='12345678000199', telefone='27999999999', email='teste@example.com'))
        self.db.equipamentos.insert_one(dict(id_equipamento=1, id_fornecedor=1,
            nome='Impressora', modelo='Teste', numero_serie='TEST-1', data_aquisicao=datetime(2025, 1, 1)))
        self.db.manutencoes.create_index('id_manutencao', unique=True)
        self.controller = Controller_Manutencao(self.mongo)

    def novo(self, custo='150.00'):
        return Manutencao(self.controller.carregar_equipamento(1), date(2026, 11, 17),
                          'Preventiva', 'Concluida', 'Inspeção com aspas: d\'água', Decimal(custo))

    def relatorio(self, metodo):
        with patch('reports.relatorios.MongoQueries', return_value=self.mongo), \
                patch('builtins.input', return_value=''), redirect_stdout(io.StringIO()):
            return getattr(Relatorio(), metodo)()

    def test_crud_com_datas_e_associacoes_reais(self):
        novo = self.novo()
        identificador = self.controller.inserir(novo)
        self.assertEqual(identificador, 1)
        lido = self.controller.buscar_por_id(identificador)
        self.assertEqual(lido.get_data_manutencao(), date(2026, 11, 17))
        self.assertEqual(lido.get_custo(), Decimal('150.00'))
        self.assertTrue(self.controller.atualizar(lido))
        self.assertEqual(len(self.controller.listar()), 1)
        self.assertTrue(self.controller.remover(identificador))
        self.assertFalse(self.controller.remover(identificador))

    def test_join_e_group_compartilhado(self):
        self.controller.inserir(self.novo('150.00'))
        self.controller.inserir(self.novo('280.50'))
        dados = self.relatorio('get_relatorio_manutencoes')
        self.assertEqual(len(dados), 2)
        self.assertEqual(set(dados.fornecedor), {'Fornecedor teste'})
        grupo = self.relatorio('get_relatorio_custo_por_equipamento').iloc[0]
        self.assertEqual(grupo.quantidade_manutencoes, 2)
        self.assertEqual(grupo.custo_total, 430.50)

    def test_relatorios_sem_manutencoes(self):
        self.assertTrue(self.relatorio('get_relatorio_manutencoes').empty)
        grupo = self.relatorio('get_relatorio_custo_por_equipamento').iloc[0]
        self.assertEqual(grupo.quantidade_manutencoes, 0)
        self.assertEqual(grupo.custo_total, 0)

    def test_join_exclui_referencia_ausente(self):
        self.db.manutencoes.insert_one(dict(id_manutencao=99, id_equipamento=999))
        self.assertTrue(self.relatorio('get_relatorio_manutencoes').empty)

    def test_equipamento_ausente_nao_grava(self):
        novo = self.novo()
        self.db.equipamentos.delete_one({'id_equipamento': 1})
        with self.assertRaises(ValueError):
            self.controller.inserir(novo)
        self.assertEqual(self.db.manutencoes.count_documents({}), 0)

    def test_cascata_equipamento_preserva_cancelamento(self):
        from controller.controller_equipamento import Controller_Equipamento
        self.controller.inserir(self.novo())
        with patch('controller.controller_equipamento.MongoQueries', return_value=self.mongo), \
                patch('builtins.input', side_effect=['1', 'S', 'N']), redirect_stdout(io.StringIO()):
            self.assertFalse(Controller_Equipamento().excluir_equipamento())
        self.assertEqual(self.db.manutencoes.count_documents({}), 1)
        with patch('controller.controller_equipamento.MongoQueries', return_value=self.mongo), \
                patch('builtins.input', side_effect=['1', 'S', 'S']), redirect_stdout(io.StringIO()):
            self.assertTrue(Controller_Equipamento().excluir_equipamento())
        self.assertEqual(self.db.manutencoes.count_documents({}), 0)

    def test_preparo_preserva_banco_preenchido(self):
        def proibido():
            raise AssertionError('Oracle não deve ser chamado')
        with redirect_stdout(io.StringIO()):
            contagens = preparar(self.mongo, leitor=proibido)
        self.assertEqual(contagens['fornecedores'], 1)

    def test_preparo_valida_leitura_antes_de_gravar(self):
        self.db.fornecedores.delete_many({})
        self.db.equipamentos.delete_many({})
        def falha():
            raise RuntimeError('Erro de leitura')
        with self.assertRaises(RuntimeError):
            preparar(self.mongo, leitor=falha)
        self.assertEqual(self.db.fornecedores.count_documents({}), 0)

    def test_carga_e_segunda_execucao_sem_duplicar(self):
        self.db.fornecedores.delete_many({})
        self.db.equipamentos.delete_many({})
        dados = {'fornecedores': [dict(id_fornecedor=7, cnpj='12345678000111')],
                 'equipamentos': [], 'manutencoes': []}
        with redirect_stdout(io.StringIO()):
            preparar(self.mongo, leitor=lambda: dados)
            preparar(self.mongo, leitor=lambda: dados)
        self.assertEqual(self.db.fornecedores.count_documents({}), 1)

    def test_programa_completo_cadastro_relatorios_alteracao_cancelamento_exclusao(self):
        import principal
        respostas = [
            '2', '3', '1', '17/11/2026', 'Preventiva', 'Aberta', 'Teste integrado', '280,50', 'N',
            '1', '1', '', '2', '', '0',
            '3', '3', '1', '1', '18/11/2026', 'Corretiva', 'Concluida', 'Teste atualizado', '300', 'N',
            '4', '3', '1', 'N',
            '4', '3', '1', 'S', 'N', '5']
        saida = io.StringIO()
        with patch.object(principal, 'ctrl_manutencao', self.controller), \
                patch('utils.splash_screen.MongoQueries', return_value=self.mongo), \
                patch('reports.relatorios.MongoQueries', return_value=self.mongo), \
                patch('builtins.input', side_effect=respostas), redirect_stdout(saida):
            principal.run()
        texto = saida.getvalue()
        self.assertIn('Manutenção inserida com ID 1.', texto)
        self.assertIn('Manutenção atualizada.', texto)
        self.assertIn('Exclusão cancelada.', texto)
        self.assertIn('Manutenção removida.', texto)
        self.assertIn('Obrigado por utilizar', texto)
        self.assertEqual(self.db.manutencoes.count_documents({}), 0)

