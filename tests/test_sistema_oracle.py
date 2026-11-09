"""Executa o programa real em subprocessos, com dados próprios no Oracle de testes."""

import os
import subprocess
import unittest
from decimal import Decimal
from uuid import uuid4

from tests.oracle_ambiente import RAIZ, obter_conexao_teste


@unittest.skipUnless(os.environ.get("FAESA_ORACLE_TESTS") == "1", "Teste completo Oracle desativado.")
class TestSistemaOracle(unittest.TestCase):
    execucoes = 0

    def setUp(self):
        self.conexao = obter_conexao_teste()
        self.addCleanup(self.conexao.close)
        self.marca = "C2-" + uuid4().hex[:8]
        self.cnpjs = [str(uuid4().int % (10 ** 14)).zfill(14) for _ in range(2)]
        self.series = [self.marca + "-" + letra for letra in ("A", "B")]
        self.addCleanup(self.limpar_dados_proprios)
        local = dict(linha.split("=", 1) for linha in (RAIZ / ".env.oracle-test").read_text().splitlines() if "=" in linha)
        self.ambiente = os.environ.copy()
        for destino, origem in (("ORACLE_USER", "ORACLE_TEST_USER"), ("ORACLE_PASSWORD", "ORACLE_TEST_PASSWORD"), ("ORACLE_DSN", "ORACLE_TEST_DSN")):
            self.ambiente[destino] = os.environ.get(origem, local[origem])
        self.ambiente["PATH"] = str(RAIZ / ".venv/bin") + os.pathsep + os.environ["PATH"]
        self.ambiente["PYTHONDONTWRITEBYTECODE"] = "1"

    @classmethod
    def tearDownClass(cls):
        print(f"Execuções reais de cd src && python3 principal.py: {cls.execucoes}")

    def consultar(self, sql, parametros=None):
        with self.conexao.cursor() as cursor:
            cursor.execute(sql, parametros or {})
            return cursor.fetchall()

    def limpar_dados_proprios(self):
        self.conexao.rollback()
        with self.conexao.cursor() as cursor:
            # Seleção por CNPJ aleatório e marca exclusiva: preserva quaisquer outros registros.
            cursor.execute("SELECT id_fornecedor FROM fornecedores WHERE cnpj IN (:a, :b) AND nome LIKE :marca",
                           {"a": self.cnpjs[0], "b": self.cnpjs[1], "marca": self.marca + "%"})
            fornecedores = [linha[0] for linha in cursor.fetchall()]
            for id_fornecedor in fornecedores:
                cursor.execute("DELETE FROM manutencoes WHERE id_equipamento IN (SELECT id_equipamento FROM equipamentos WHERE id_fornecedor = :id)", {"id": id_fornecedor})
                cursor.execute("DELETE FROM equipamentos WHERE id_fornecedor = :id", {"id": id_fornecedor})
                cursor.execute("DELETE FROM fornecedores WHERE id_fornecedor = :id", {"id": id_fornecedor})
        self.conexao.commit()

    def executar(self, respostas):
        resultado = subprocess.run(["/bin/bash", "-c", "cd src && python3 principal.py"],
                                   cwd=RAIZ, env=self.ambiente, input="\n".join(map(str, respostas)) + "\n",
                                   capture_output=True, text=True, timeout=45)
        type(self).execucoes += 1
        self.assertEqual(resultado.returncode, 0, resultado.stderr + resultado.stdout)
        self.assertNotIn("Traceback", resultado.stderr)
        self.assertNotIn("Não foi possível concluir a operação", resultado.stdout)
        self.assertNotIn("Não foi possível consultar as contagens", resultado.stdout)
        self.assertIn("Obrigado por utilizar", resultado.stdout)
        return resultado.stdout

    def cadastrar_cadeias(self):
        respostas = ["2"]
        for i in range(2):
            respostas += ["1", self.cnpjs[i], self.marca + " Fornecedor " + str(i), "27999990000", "teste@example.invalid", "s" if i == 0 else "n"]
        texto = self.executar(respostas + ["5"])
        for trecho in ("SISTEMA DE MANUTENÇÃO", "Carlos Henrique Fraga", "Lucas Aguiar", "Vanessa Lonardelli", "2026/2", "FORNECEDORES", "EQUIPAMENTOS", "MANUTENÇÕES"):
            self.assertIn(trecho, texto)
        fornecedores = [int(self.consultar("SELECT id_fornecedor FROM fornecedores WHERE cnpj = :cnpj", {"cnpj": cnpj})[0][0]) for cnpj in self.cnpjs]
        respostas = ["2"]
        for i in range(2):
            respostas += ["2", fornecedores[i], self.marca + " Equipamento " + str(i), "Modelo teste", self.series[i], "28/10/2026", "s" if i == 0 else "n"]
        self.executar(respostas + ["5"])
        equipamentos = [int(self.consultar("SELECT id_equipamento FROM equipamentos WHERE numero_serie = :serie", {"serie": serie})[0][0]) for serie in self.series]
        respostas = ["2"]
        for i in range(2):
            respostas += ["3", equipamentos[i], "28/10/2026", "Preventiva", "Agendada", self.marca + " Manutenção " + str(i), "12,34" if i == 0 else "10,00", "s" if i == 0 else "n"]
        self.executar(respostas + ["5"])
        manutencoes = [int(self.consultar("SELECT id_manutencao FROM manutencoes WHERE descricao = :descricao", {"descricao": self.marca + " Manutenção " + str(i)})[0][0]) for i in range(2)]
        return fornecedores, equipamentos, manutencoes

    def test_fluxo_completo_das_tres_entidades(self):
        fornecedores, equipamentos, manutencoes = self.cadastrar_cadeias()
        self.executar(["3", "1", fornecedores[0], self.marca + " Fornecedor D'Ávila", "", "", "", "s",
                       "2", equipamentos[0], self.marca + " Equipamento atualizado", "", "", "", "", "s",
                       "3", manutencoes[0], equipamentos[1], "28/10/2026", "Corretiva", "Concluida", self.marca + " Manutenção atualizada", "42,01", "n", "5"])
        self.assertIn("D'Ávila", self.consultar("SELECT nome FROM fornecedores WHERE id_fornecedor = :id", {"id": fornecedores[0]})[0][0])
        self.assertIn("atualizado", self.consultar("SELECT nome FROM equipamentos WHERE id_equipamento = :id", {"id": equipamentos[0]})[0][0])
        linha = self.consultar("SELECT id_equipamento, status, custo FROM manutencoes WHERE id_manutencao = :id", {"id": manutencoes[0]})[0]
        self.assertEqual(linha[:2], (equipamentos[1], "Concluida"))
        self.assertEqual(Decimal(str(linha[2])), Decimal("42.01"))
        relatorios = self.executar(["1", "1", "", "2", "", "0", "5"])
        self.assertIn("Custo Total de Manutenções por Equipamento", relatorios)
        self.assertIn("Manutenções com Equipamento e Fornecedor", relatorios)
        self.assertIn("52.01", relatorios)
        self.assertIn(self.marca + " Manutenção atualizada", relatorios)
        for entidade, tabela, coluna, id_ in (("3", "manutencoes", "id_manutencao", manutencoes[0]), ("2", "equipamentos", "id_equipamento", equipamentos[1]), ("1", "fornecedores", "id_fornecedor", fornecedores[1])):
            texto = self.executar(["4", entidade, id_, "n", "5"])
            self.assertIn("Exclusão cancelada", texto)
            self.assertEqual(self.consultar(f"SELECT COUNT(*) FROM {tabela} WHERE {coluna} = :id", {"id": id_})[0][0], 1)
        texto = self.executar(["4", "2", equipamentos[1], "s", "n", "5"])
        self.assertIn("não pode ser excluído", texto)
        texto = self.executar(["4", "1", fornecedores[1], "s", "n", "5"])
        self.assertIn("não pode ser excluído", texto)
        self.assertEqual(len(self.consultar("SELECT id_manutencao FROM manutencoes WHERE id_equipamento = :id", {"id": equipamentos[1]})), 2)
        respostas = ["4"]
        for entidade, ids in (("3", manutencoes), ("2", equipamentos), ("1", fornecedores)):
            for id_ in ids:
                respostas += [entidade, id_, "s", "s"]
        respostas[-1] = "n"
        self.executar(respostas + ["5"])
        self.assertEqual(self.consultar("SELECT COUNT(*) FROM fornecedores WHERE cnpj IN (:a, :b)", {"a": self.cnpjs[0], "b": self.cnpjs[1]})[0][0], 0)

    def test_exclusao_confirmada_dos_filhos(self):
        fornecedores, equipamentos, manutencoes = self.cadastrar_cadeias()
        self.executar(["4", "1", fornecedores[0], "s", "s", "n", "5"])
        self.assertEqual(self.consultar("SELECT COUNT(*) FROM manutencoes WHERE id_manutencao = :id", {"id": manutencoes[0]})[0][0], 0)
        self.assertEqual(self.consultar("SELECT COUNT(*) FROM equipamentos WHERE id_equipamento = :id", {"id": equipamentos[0]})[0][0], 0)
        self.executar(["4", "2", equipamentos[1], "s", "s", "n", "5"])
        self.assertEqual(self.consultar("SELECT COUNT(*) FROM manutencoes WHERE id_manutencao = :id", {"id": manutencoes[1]})[0][0], 0)

    def test_entradas_invalidas_e_retorno_aos_menus(self):
        texto = self.executar(["abc", "-1", "9", "2", "x", "0", "3", "9", "0", "4", "0", "1", "9", "0", "5"])
        self.assertIn("Opção inválida", texto)
        texto = self.executar(["2", "1", "cnpj inválido", "n", "5"])
        self.assertIn("CNPJ inválido", texto)
        _, equipamentos, _ = self.cadastrar_cadeias()
        texto = self.executar(["2", "3", equipamentos[0], "28/10/2026", "Preventiva", "Agendada", self.marca + " Inválida", "1e1000000", "s",
                              "3", equipamentos[0], "31/02/2026", "s", "3", "999999999", "n", "5"])
        self.assertIn("Custo", texto)
        self.assertIn("Equipamento não encontrado", texto)
        self.assertEqual(self.consultar("SELECT COUNT(*) FROM manutencoes WHERE descricao = :descricao", {"descricao": self.marca + " Inválida"})[0][0], 0)
