from conexion.mongo_queries import MongoQueries
from utils import config

class SplashScreen:

    def __init__(self):
        # Nome(s) do(s) criador(es)
        self.created_by = ["Carlos Henrique Fraga", "Lucas Aguiar", "Vanessa Lonardelli"]
        self.professor = "Prof. M.Sc. Howard Roatti"
        self.disciplina = "Banco de Dados"
        self.semestre = "2026/2"

    def get_total(self, colecao:str) -> int:
        # Conta os documentos da coleção no MongoDB (equivale ao count(1) do SQL)
        mongo = MongoQueries()
        mongo.connect()
        total = mongo.db[colecao].count_documents({})
        mongo.close()
        return total

    def get_updated_screen(self):
        # Monta a lista de integrantes, um por linha, alinhados
        integrantes = "\n        #              ".join(self.created_by)

        return f"""
        ########################################################
        #       SISTEMA DE MANUTENÇÃO DE EQUIPAMENTOS
        #
        #  TOTAL DE DOCUMENTOS:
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