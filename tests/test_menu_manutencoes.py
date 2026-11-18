import unittest
from datetime import date
from unittest.mock import MagicMock, Mock

from model.manutencoes import Manutencao
from view.menu_manutencoes import executar_menu
from tests.apoio import EquipamentoTeste


class TestMenuManutencoes(unittest.TestCase):
    def setUp(self):
        self.controller = MagicMock()
        self.manutencao = Manutencao(EquipamentoTeste(3), date(2026, 10, 25),
                                    "Preventiva", "Agendada", "Revisão", "1.00", 7)
        self.controller.listar_equipamentos.return_value = True
        self.controller.listar.return_value = [self.manutencao]
        self.controller.buscar_por_id.return_value = self.manutencao
        self.controller.carregar_equipamento.side_effect = EquipamentoTeste
        self.saidas = []

    def executar(self, respostas):
        executar_menu(self.controller, Mock(side_effect=respostas), self.saidas.append)

    def test_menu_repete_apos_opcao_invalida(self):
        self.executar(["x", "1", "0"])
        self.assertIn("Opção inválida.", self.saidas)
        self.controller.listar.assert_called_once()

    def test_lista_vazia_nao_pede_id_de_exclusao(self):
        self.controller.listar.return_value = []
        self.executar(["4", "0"])
        self.controller.remover.assert_not_called()
        self.assertIn("Nenhuma manutenção cadastrada.", self.saidas)

    def test_remocao_cancelada(self):
        self.executar(["4", "7", "n", "0"])
        self.controller.remover.assert_not_called()
        self.assertIn("Exclusão cancelada.", self.saidas)

    def test_remocao_confirmada(self):
        self.controller.remover.return_value = True
        self.executar(["4", "7", "s", "0"])
        self.controller.remover.assert_called_once_with(7)
        self.assertIn("Manutenção removida.", self.saidas)

    def test_insercao_com_virgula_decimal(self):
        self.controller.inserir.return_value = 8
        self.executar(["2", "3", "25/10/2026", "Preventiva", "Agendada", "Revisão", "12,34", "0"])
        modelo = self.controller.inserir.call_args.args[0]
        self.assertEqual(str(modelo.get_custo()), "12.34")
        self.assertEqual(modelo.get_data_manutencao(), date(2026, 10, 25))

    def test_atualizacao_mostra_resultado_e_preserva_pk(self):
        self.controller.atualizar.return_value = True
        self.executar(["3", "7", "3", "25/10/2026", "Corretiva", "Concluida", "Troca", "2", "0"])
        self.assertEqual(self.controller.atualizar.call_args.args[0].get_id_manutencao(), 7)
        self.assertEqual(self.controller.buscar_por_id.call_count, 2)
        self.assertIn("Manutenção atualizada.", self.saidas)

    def test_erro_de_entrada_retorna_ao_menu(self):
        self.executar(["2", "id inválido", "0"])
        self.controller.inserir.assert_not_called()

    def test_custo_extremo_retorna_ao_menu(self):
        self.executar(["2", "3", "28/10/2026", "Preventiva", "Agendada", "Revisão", "1e1000000", "0"])
        self.controller.inserir.assert_not_called()
        self.assertTrue(any("Custo" in linha for linha in self.saidas))

    def test_erro_de_conexao_tratado_retorna_ao_menu(self):
        from controller.controller_manutencao import ErroManutencao
        self.controller.listar.side_effect = ErroManutencao("Verifique a conexão.")
        self.executar(["1", "0"])
        self.assertIn("Verifique a conexão.", self.saidas)

    def test_id_inexistente_nao_exclui(self):
        self.controller.buscar_por_id.return_value = None
        self.executar(["4", "99", "0"])
        self.controller.remover.assert_not_called()
        self.assertIn("Manutenção não encontrada.", self.saidas)

    def test_sem_equipamentos_nao_pede_dados_nem_insere(self):
        self.controller.listar_equipamentos.return_value = False
        self.executar(["2", "0"])
        self.controller.carregar_equipamento.assert_not_called()
        self.controller.inserir.assert_not_called()

    def test_equipamentos_sao_listados_antes_do_id(self):
        eventos = []
        self.controller.listar_equipamentos.side_effect = lambda: eventos.append("listar") or True
        self.controller.carregar_equipamento.side_effect = lambda id_: eventos.append("buscar") or EquipamentoTeste(id_)
        self.executar(["2", "3", "25/10/2026", "Preventiva", "Agendada", "Revisão", "12,34", "0"])
        self.assertEqual(eventos, ["listar", "buscar"])


if __name__ == "__main__":
    unittest.main()
