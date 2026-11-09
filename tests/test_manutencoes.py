import unittest
from datetime import date, datetime
from decimal import Decimal

from model.manutencoes import Manutencao
from tests.apoio import EquipamentoTeste


class TestManutencao(unittest.TestCase):
    def criar(self, **alteracoes):
        dados = dict(equipamento=EquipamentoTeste(3), data_manutencao=date(2026, 10, 25),
                     tipo_manutencao="Preventiva", status="Agendada",
                     descricao="Revisão geral", custo=Decimal("280.50"))
        dados.update(alteracoes)
        return Manutencao(**dados)

    def test_associacao_e_campos(self):
        equipamento = EquipamentoTeste(3)
        manutencao = self.criar(equipamento=equipamento)
        self.assertIs(manutencao.get_equipamento(), equipamento)
        self.assertEqual(manutencao.get_id_equipamento(), 3)
        self.assertIsNone(manutencao.get_id_manutencao())
        self.assertEqual(manutencao.get_data_manutencao(), date(2026, 10, 25))
        self.assertEqual(manutencao.get_tipo_manutencao(), "Preventiva")
        self.assertEqual(manutencao.get_status(), "Agendada")
        self.assertEqual(manutencao.get_descricao(), "Revisão geral")
        self.assertIsInstance(manutencao.get_custo(), Decimal)
        self.assertEqual(manutencao.get_custo(), Decimal("280.50"))

    def test_setters_e_to_string(self):
        manutencao = self.criar()
        manutencao.set_id_manutencao(12)
        manutencao.set_equipamento(EquipamentoTeste(4))
        manutencao.set_data_manutencao(date(2026, 10, 26))
        manutencao.set_tipo_manutencao("Corretiva")
        manutencao.set_status("Concluida")
        manutencao.set_descricao(" Troca de peça ")
        manutencao.set_custo("0.10")
        texto = manutencao.to_string()
        for trecho in ("12", "Equipamento: 4", "26/10/2026", "Corretiva",
                       "Concluida", "Troca de peça", "0.10"):
            self.assertIn(trecho, texto)

    def test_ids_invalidos(self):
        for valor in (0, -1, True, "2", 1.5):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.criar(id_manutencao=valor)
            with self.subTest(equipamento=valor), self.assertRaises(ValueError):
                self.criar(equipamento=EquipamentoTeste(valor))

    def test_exige_associacao_em_vez_de_id_solto(self):
        for valor in (None, 1, "equipamento"):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.criar(equipamento=valor)

    def test_equipamento_ainda_sem_id(self):
        self.assertIsNone(self.criar(equipamento=EquipamentoTeste(None)).get_id_equipamento())

    def test_datas_invalidas(self):
        for valor in (None, "25/10/2026", datetime(2026, 10, 25)):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.criar(data_manutencao=valor)

    def test_textos_obrigatorios_e_limites(self):
        for campo, limite in (("tipo_manutencao", 20), ("status", 20), ("descricao", 255)):
            for valor in (None, "", "  ", "x" * (limite + 1)):
                with self.subTest(campo=campo, valor=valor), self.assertRaises(ValueError):
                    self.criar(**{campo: valor})
            self.criar(**{campo: "x" * limite})

    def test_custo_invalido_nao_e_arredondado(self):
        for valor in (None, True, "abc", "NaN", "Infinity", "1.001", "10000000"):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.criar(custo=valor)

    def test_limites_reais_do_number_e_centavos(self):
        for valor in ("0.00", "0.01", "9999999.99", "-9999999.99", "280.50"):
            with self.subTest(valor=valor):
                self.assertEqual(self.criar(custo=valor).get_custo(), Decimal(valor))

    def test_custos_extremos_sao_rejeitados_sem_overflow(self):
        for valor in ("1e1000000", "-1e1000000", "sNaN", "9e999999999999999999"):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.criar(custo=valor)

    def test_setter_invalido_preserva_valor_anterior(self):
        manutencao = self.criar()
        with self.assertRaises(ValueError):
            manutencao.set_custo("1.001")
        self.assertEqual(manutencao.get_custo(), Decimal("280.50"))


if __name__ == "__main__":
    unittest.main()
