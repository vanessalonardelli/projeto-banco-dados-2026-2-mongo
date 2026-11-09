"""CRUD com SQL textual, utilizando a conexão compartilhada por OracleQueries."""

from datetime import datetime

from oracledb import Error as OracleError

from conexion.oracle_queries import OracleQueries

from model.manutencoes import Manutencao


class ErroManutencao(RuntimeError):
    """Erro de banco que pode ser apresentado pelo menu."""


class Controller_Manutencao:
    COLUNAS = (
        "id_manutencao, id_equipamento, data_manutencao, "
        "tipo_manutencao, status, descricao, custo"
    )

    def __init__(self, oracle=None, buscar_equipamento=None):
        self.oracle = oracle
        self._buscar_equipamento = buscar_equipamento

    @property
    def conexao(self):
        if self.oracle is None:
            self.oracle = OracleQueries(can_write=True)
        if self.oracle.conn is None:
            self.oracle.connect()
        return self.oracle.conn

    @staticmethod
    def sql_texto(valor):
        # O edital exige SQL em texto: aspas do usuário são duplicadas.
        return "'" + valor.replace("'", "''") + "'"

    def _rollback(self):
        try:
            self.conexao.rollback()
        except OracleError:
            pass  # Uma conexão encerrada não deve esconder o erro original.

    @staticmethod
    def _mensagem_erro(erro):
        codigo = getattr(erro.args[0], "code", None) if erro.args else None
        mensagens = {
            1: "Já existe um registro com essa chave.",
            2291: "O equipamento informado não existe ou foi removido.",
            2292: "O registro possui dependências e não pode ser removido.",
            12899: "Um dos textos excede o tamanho permitido pelo Oracle.",
            1438: "Um valor numérico excede o tamanho permitido pelo Oracle.",
        }
        return mensagens.get(codigo, "Não foi possível concluir a operação no Oracle. Verifique a conexão.")

    def _consultar(self, sql):
        try:
            with self.conexao.cursor() as cursor:
                cursor.execute(sql)
                return cursor.fetchall()
        except OracleError as erro:
            raise ErroManutencao(self._mensagem_erro(erro)) from erro

    def existe(self, id_manutencao):
        Manutencao.validar_id(id_manutencao, "ID da manutenção")
        sql = f"SELECT id_manutencao FROM manutencoes WHERE id_manutencao = {id_manutencao}"
        return bool(self._consultar(sql))

    def carregar_equipamento(self, id_equipamento):
        """Busca o equipamento e seu fornecedor pela controladora compartilhada."""
        Manutencao.validar_id(id_equipamento, "ID do equipamento")
        if self._buscar_equipamento is None:
            from controller.controller_equipamento import Controller_Equipamento
            self.conexao  # Garante a conexão antes da busca compartilhada.
            equipamento = Controller_Equipamento().busca_equipamento(self.oracle, id_equipamento)
        else:
            equipamento = self._buscar_equipamento(id_equipamento)
        if equipamento is None:
            raise ValueError("Equipamento não encontrado.")
        if equipamento.get_id_equipamento() != id_equipamento:
            raise ValueError("O carregador retornou um equipamento com ID diferente.")
        return equipamento

    def _montar_modelo(self, linha):
        id_manutencao, id_equipamento, data, tipo, status, descricao, custo = linha
        if isinstance(data, datetime):
            data = data.date()
        return Manutencao(
            equipamento=self.carregar_equipamento(int(id_equipamento)),
            data_manutencao=data, tipo_manutencao=tipo, status=status,
            descricao=descricao, custo=custo, id_manutencao=int(id_manutencao),
        )

    def buscar_por_id(self, id_manutencao):
        Manutencao.validar_id(id_manutencao, "ID da manutenção")
        sql = f"SELECT {self.COLUNAS} FROM manutencoes WHERE id_manutencao = {id_manutencao}"
        linhas = self._consultar(sql)
        return self._montar_modelo(linhas[0]) if linhas else None

    def listar(self):
        sql = f"SELECT {self.COLUNAS} FROM manutencoes ORDER BY id_manutencao"
        return [self._montar_modelo(linha) for linha in self._consultar(sql)]

    def _parametros(self, manutencao):
        if not isinstance(manutencao, Manutencao):
            raise ValueError("Informe um objeto Manutencao.")
        id_equipamento = manutencao.get_id_equipamento()
        Manutencao.validar_id(id_equipamento, "ID do equipamento")
        return {
            "id_equipamento": id_equipamento,
            "data_manutencao": manutencao.get_data_manutencao(),
            "tipo_manutencao": manutencao.get_tipo_manutencao(),
            "status": manutencao.get_status(),
            "descricao": manutencao.get_descricao(),
            "custo": manutencao.get_custo(),
        }

    def _validar_fk(self, id_equipamento):
        sql = f"SELECT id_equipamento FROM equipamentos WHERE id_equipamento = {id_equipamento}"
        if not self._consultar(sql):
            raise ValueError("Equipamento não encontrado. Cadastre-o antes da manutenção.")

    def inserir(self, manutencao):
        parametros = self._parametros(manutencao)
        if manutencao.get_id_manutencao() is not None:
            raise ValueError("A chave de uma nova manutenção deve ser None; o Oracle a gera.")
        self._validar_fk(parametros["id_equipamento"])
        try:
            with self.conexao.cursor() as cursor:
                cursor.execute("SELECT seq_manutencoes.NEXTVAL FROM dual")
                id_manutencao = int(cursor.fetchone()[0])
                sql = (
                    "INSERT INTO manutencoes (id_manutencao, id_equipamento, data_manutencao, "
                    "tipo_manutencao, status, descricao, custo) VALUES ("
                    f"{id_manutencao}, {parametros['id_equipamento']}, "
                    f"TO_DATE('{parametros['data_manutencao'].isoformat()}', 'YYYY-MM-DD'), "
                    f"{self.sql_texto(parametros['tipo_manutencao'])}, "
                    f"{self.sql_texto(parametros['status'])}, "
                    f"{self.sql_texto(parametros['descricao'])}, {parametros['custo']:.2f})"
                )
                cursor.execute(sql)
            self.conexao.commit()
        except OracleError as erro:
            self._rollback()
            raise ErroManutencao(self._mensagem_erro(erro)) from erro
        manutencao.set_id_manutencao(id_manutencao)
        return id_manutencao

    def _gravar(self, sql):
        try:
            with self.conexao.cursor() as cursor:
                cursor.execute(sql)
                alterou = cursor.rowcount > 0
            self.conexao.commit()
            return alterou
        except OracleError as erro:
            self._rollback()
            raise ErroManutencao(self._mensagem_erro(erro)) from erro

    def atualizar(self, manutencao):
        parametros = self._parametros(manutencao)
        id_manutencao = manutencao.get_id_manutencao()
        if not self.existe(id_manutencao):
            return False
        self._validar_fk(parametros["id_equipamento"])
        sql = (
            f"UPDATE manutencoes SET id_equipamento = {parametros['id_equipamento']}, "
            f"data_manutencao = TO_DATE('{parametros['data_manutencao'].isoformat()}', 'YYYY-MM-DD'), "
            f"tipo_manutencao = {self.sql_texto(parametros['tipo_manutencao'])}, "
            f"status = {self.sql_texto(parametros['status'])}, "
            f"descricao = {self.sql_texto(parametros['descricao'])}, custo = {parametros['custo']:.2f} "
            f"WHERE id_manutencao = {id_manutencao}"
        )
        return self._gravar(sql)

    def remover(self, id_manutencao):
        if not self.existe(id_manutencao):
            return False
        sql = f"DELETE FROM manutencoes WHERE id_manutencao = {id_manutencao}"
        return self._gravar(sql)

    def _executar_tela(self, operacao):
        if self.oracle is not None:
            return operacao(self)
        with OracleQueries(can_write=True) as oracle:
            self.oracle = oracle
            try:
                return operacao(self)
            finally:
                self.oracle = None

    def inserir_manutencao(self):
        from view.menu_manutencoes import inserir_manutencao
        return self._executar_tela(inserir_manutencao)

    def atualizar_manutencao(self):
        from view.menu_manutencoes import atualizar_manutencao
        return self._executar_tela(atualizar_manutencao)

    def excluir_manutencao(self):
        from view.menu_manutencoes import excluir_manutencao
        return self._executar_tela(excluir_manutencao)
