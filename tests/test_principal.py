import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, call, patch

import oracledb
import principal
from reports.relatorios import Relatorio


class TestPrincipal(unittest.TestCase):
    def executar(self, respostas, **patches):
        saida = io.StringIO()
        with patch.object(principal.tela_inicial, "get_updated_screen", return_value="Splash de teste"), patch("builtins.input", side_effect=respostas), redirect_stdout(saida):
            principal.run()
        return saida.getvalue()

    def test_opcao_invalida_nao_encerra(self):
        texto = self.executar(["abc", "9", "5"])
        self.assertIn("Opção inválida", texto)
        self.assertIn("Obrigado", texto)

    def test_insercao_pergunta_e_repete_submenu(self):
        with patch.object(principal, "inserir") as inserir:
            self.executar(["2", "1", "s", "3", "n", "5"])
        self.assertEqual(inserir.call_args_list, [call(1), call(3)])

    def test_atualizacao_pergunta_e_repete_submenu(self):
        with patch.object(principal, "atualizar") as atualizar:
            self.executar(["3", "1", "s", "2", "s", "3", "n", "5"])
        self.assertEqual(atualizar.call_args_list, [call(1), call(2), call(3)])

    def test_exclusao_cancelada_volta_direto_ao_principal(self):
        with patch.object(principal, "excluir", return_value=False) as excluir:
            texto = self.executar(["4", "3", "5"])
        excluir.assert_called_once_with(3)
        self.assertNotIn("Deseja remover mais", texto)

    def test_interface_error_na_operacao_nao_encerra(self):
        with patch.object(principal, "inserir", side_effect=oracledb.InterfaceError("encerrada")):
            texto = self.executar(["2", "1", "n", "5"])
        self.assertIn("Verifique a conexão", texto)
        self.assertIn("Obrigado", texto)

    def test_relatorios_repetem_ate_voltar(self):
        with patch.object(principal, "reports") as reports:
            self.executar(["1", "1", "2", "0", "5"])
        self.assertEqual(reports.call_args_list, [call(1), call(2)])

    def test_resposta_de_repeticao_invalida_pede_novamente(self):
        with patch.object(principal, "inserir"):
            texto = self.executar(["2", "1", "talvez", "n", "5"])
        self.assertIn("Resposta inválida", texto)

    def test_relatorio_carrega_somente_as_duas_consultas_atuais(self):
        relatorio = Relatorio()
        self.assertIn("GROUP BY", relatorio.query_relatorio_custo_por_equipamento)
        self.assertIn("JOIN fornecedores", relatorio.query_relatorio_manutencoes)
        self.assertFalse(relatorio.query_relatorio_manutencoes.endswith(";"))

    def test_cancelamento_dos_controladores_compartilhados(self):
        from controller.controller_fornecedor import Controller_Fornecedor
        from controller.controller_equipamento import Controller_Equipamento
        for modulo, classe, metodo, listar, buscar in (
            ("controller.controller_fornecedor", Controller_Fornecedor, "excluir_fornecedor", "listar_fornecedores", "busca_fornecedor"),
            ("controller.controller_equipamento", Controller_Equipamento, "excluir_equipamento", "listar_equipamentos", "busca_equipamento"),
        ):
            with self.subTest(classe=classe):
                controller = classe()
                with patch(modulo + ".OracleQueries") as oracle, patch.object(controller, listar, return_value=True), patch.object(controller, "ler_id", return_value=1), patch.object(controller, buscar, return_value=Mock()), patch("builtins.input", return_value="n"), redirect_stdout(io.StringIO()):
                    self.assertIs(getattr(controller, metodo)(), False)
                oracle.return_value.write.assert_not_called()
