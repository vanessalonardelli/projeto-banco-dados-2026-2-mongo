from conexion.oracle_queries import OracleQueries
from utils import config

class SplashScreen:

    def __init__(self):
        # Nome(s) do(s) criador(es)
        self.created_by = ["Carlos Henrique Fraga", "Lucas Aguiar", "Vanessa Lonardelli"]
        self.professor = "Prof. M.Sc. Howard Roatti"
        self.disciplina = "Banco de Dados"
        self.semestre = "2026/2"

    def get_total(self, tabela:str) -> int:
        # Cria uma conexão somente leitura com o banco
        oracle = OracleQueries()
        oracle.connect()
        # Monta a consulta de contagem (select count(1) as total_tabela from tabela)
        query = config.QUERY_COUNT.format(tabela=tabela)
        # Retorna o total de registros computado pela query
        return oracle.sqlToDataFrame(query)[f"total_{tabela}"].values[0]

    def get_updated_screen(self):
        # Monta a lista de integrantes, um por linha, alinhados
        integrantes = "\n        #              ".join(self.created_by)

        return f"""
        ########################################################
        #       SISTEMA DE MANUTENÇÃO DE EQUIPAMENTOS
        #
        #  TOTAL DE REGISTROS:
        #      1 - FORNECEDORES:     {str(self.get_total("fornecedores")).rjust(5)}
        #      2 - EQUIPAMENTOS:     {str(self.get_total("equipamentos")).rjust(5)}
        #      3 - MANUTENÇÕES:      {str(self.get_total("manutencoes")).rjust(5)}
        #
        #  CRIADO POR: {integrantes}
        #
        #  PROFESSOR:  {self.professor}
        #
        #  DISCIPLINA: {self.disciplina}
        #              {self.semestre}
        ########################################################
        """