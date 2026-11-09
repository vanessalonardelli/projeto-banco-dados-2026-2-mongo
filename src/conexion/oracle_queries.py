###########################################################################
# Author: Howard Roatti
# Created: 02/09/2022
# Last Update: 03/09/2022
#
# Essa classe auxilia na conexão com o Banco de Dados Oracle
# Documentação base: 
#                  (1) https://cx-oracle.readthedocs.io/en/latest/user_guide/sql_execution.html
#                  (2) https://cx-oracle.readthedocs.io/en/latest/user_guide/plsql_execution.html
#                  (3) https://cx-oracle.readthedocs.io/en/latest/index.html
###########################################################################
import json
import os
from pathlib import Path
import oracledb as cx_Oracle
from pandas import DataFrame

class OracleQueries:

    def __init__(self, can_write: bool = False):
        self.can_write = can_write
        self.conn = None
        self.cur = None
        self.host = "localhost"
        self.port = 1521
        self.service_name = "XEPDB1"
        self.sid = "XE"
        config = {}
        arquivo = Path(__file__).resolve().parents[2] / ".env"
        if arquivo.is_file():
            for linha in arquivo.read_text().splitlines():
                if linha.strip() and not linha.lstrip().startswith("#") and "=" in linha:
                    chave, valor = linha.split("=", 1)
                    config[chave.strip()] = valor.strip().strip("\"'")
        self.user = os.environ.get("ORACLE_USER", config.get("ORACLE_USER"))
        self.passwd = os.environ.get("ORACLE_PASSWORD", config.get("ORACLE_PASSWORD"))
        self.dsn = os.environ.get("ORACLE_DSN", config.get("ORACLE_DSN"))
        # Compatibilidade com a configuração local antiga, agora ignorada pelo Git.
        antigo = Path(__file__).resolve().parent / "passphrase/authentication.oracle"
        if not self.user and not self.passwd and antigo.is_file():
            self.user, self.passwd = antigo.read_text().strip().split(",", 1)
        if not self.user or not self.passwd:
            raise RuntimeError("Configure ORACLE_USER e ORACLE_PASSWORD no ambiente ou no .env local.")

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, tipo, erro, traceback):
        try:
            self.close()
        except cx_Oracle.Error:
            if erro is None:
                raise

    def __del__(self):
        try:
            self.close()
        except cx_Oracle.Error:
            pass

    def connectionString(self, in_container:bool=False):
        '''
        Esse método cria uma string de conexão utilizando os parâmetros necessários
        Parameters:
        - host: endereço da localização do servidor
        - port: porta a qual o Oracle está escutando
        - service_name: nome do serviço criado para o banco de dados Oracle
        - sid: id do serviço
        return: string de conexão
        '''
        if self.dsn:
            return self.dsn
        if not in_container:
            string_connection = cx_Oracle.makedsn(host=self.host,
                                                port=self.port,
                                                sid=self.sid
                                                )
        elif in_container:
            string_connection = cx_Oracle.makedsn(host=self.host,
                                                port=self.port,
                                                service_name=self.service_name
                                                )
        return string_connection

    def connect(self):
        '''
        Esse método realiza a conexão com o banco de dados Oracle
        Parameters:
        - user: nome do usuário criado para utilização do banco de dados
        - password: senha do usuário criado para utilização do banco de dados
        - dsn: string de conexão para acessar o banco de dados oracle
        - enconding: codificação de caracteres para não haver erros com caracteres em português
        return: um cursor que permite utilizar as funções da biblioteca cx_Oracle
        '''

        self.conn = cx_Oracle.connect(user=self.user,
                                      password=self.passwd,
                                      dsn=self.connectionString(in_container=True)
                                     )
        self.cur = self.conn.cursor()
        return self.cur

    def sqlToDataFrame(self, query:str) -> DataFrame:
        '''
        Esse método irá executar uma query
        Parameters:
        - query: consulta utilizada para recuperação dos dados
        return: um DataFrame da biblioteca Pandas
        '''
        self.cur.execute(query)
        rows = self.cur.fetchall()
        return DataFrame(rows, columns=[col[0].lower() for col in self.cur.description])

    def sqlToMatrix(self, query:str) -> tuple:
        '''
        Esse método irá executar uma query
        Parameters:
        - query: consulta utilizada para recuperação dos dados
        return: uma matriz (lista de listas), uma lista com os nomes das colunas(atributos) da(s) tabela(s)
        '''
        self.cur.execute(query)
        rows = self.cur.fetchall()
        matrix = [list(row) for row in rows]
        columns = [col[0].lower() for col in self.cur.description]
        return matrix, columns

    def sqlToJson(self, query:str):
        '''
        Esse método irá executar uma query
        Parameters:
        - query: consulta utilizada para recuperação dos dados
        return: um objeto json
        '''
        self.cur.execute(query)
        columns = [col[0].lower() for col in self.cur.description]
        self.cur.rowfactory = lambda *args: dict(zip(columns, args))
        rows = self.cur.fetchall()
        return json.dumps(rows, default=str)

    def write(self, query:str):
        if not self.can_write:
            raise Exception('Can\'t write using this connection')

        try:
            self.cur.execute(query)
            self.conn.commit()
        except cx_Oracle.Error:
            try:
                self.conn.rollback()
            except cx_Oracle.Error:
                pass  # Preserva o erro original se a conexão também falhou ao reverter.
            raise

    def close(self):
        cur, self.cur = self.cur, None
        conn, self.conn = self.conn, None
        try:
            if cur is not None:
                cur.close()
        finally:
            if conn is not None:
                conn.close()

    def executeDDL(self, query:str):
        '''
        Esse método irá executar o comando DDL enviado no atributo query
        Parameters:
        - query: consulta utilizada para comandos DDL
        '''
        self.cur.execute(query)