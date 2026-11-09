from model.equipamentos import Equipamento
from model.fornecedores import Fornecedor
from controller.controller_fornecedor import Controller_Fornecedor
from conexion.oracle_queries import OracleQueries


class Controller_Equipamento:

    def __init__(self):
        pass

    def inserir_equipamento(self) -> Equipamento:
        # Cria uma conexão com o banco que permite alteração
        oracle = OracleQueries(can_write=True)
        oracle.connect()

        # Lista os fornecedores disponíveis
        controller_fornecedor = Controller_Fornecedor()

        if not controller_fornecedor.listar_fornecedores(oracle):
            print("Cadastre um fornecedor antes de inserir equipamentos.")
            return None

        # Solicita o ID do fornecedor
        id_fornecedor = controller_fornecedor.ler_id(
            "ID do fornecedor do equipamento: "
        )

        if id_fornecedor is None:
            return None

        # Busca o objeto fornecedor
        fornecedor = controller_fornecedor.busca_fornecedor(
            oracle, id_fornecedor
        )

        if fornecedor is None:
            print(f"O fornecedor de ID {id_fornecedor} não existe.")
            return None

        # Solicita os dados do equipamento
        nome = self.ler_texto("Nome do equipamento: ")
        modelo = self.ler_texto("Modelo: ")
        numero_serie = self.ler_texto("Número de série: ")

        # Verifica se o número de série já está cadastrado
        if self.verifica_numero_serie_cadastrado(oracle, numero_serie):
            print(f"O número de série {numero_serie} já está cadastrado.")
            return None

        # Solicita e valida a data de aquisição
        data_aquisicao = self.ler_data("Data de aquisição (DD/MM/AAAA): ")

        if data_aquisicao is None:
            return None

        # Insere o equipamento usando a sequence para gerar o ID
        oracle.write(
            "INSERT INTO equipamentos "
            "(id_equipamento, id_fornecedor, nome, modelo, "
            "numero_serie, data_aquisicao) "
            "VALUES "
            "(seq_equipamentos.NEXTVAL, "
            f"{id_fornecedor}, "
            f"'{self.sql_texto(nome)}', "
            f"'{self.sql_texto(modelo)}', "
            f"'{self.sql_texto(numero_serie)}', "
            f"TO_DATE('{data_aquisicao}', 'DD/MM/YYYY'))"
        )

        # Recupera o ID do equipamento cadastrado
        df = oracle.sqlToDataFrame(
            "SELECT id_equipamento FROM equipamentos "
            f"WHERE numero_serie = '{self.sql_texto(numero_serie)}'"
        )

        if df.empty:
            print("Não foi possível recuperar o equipamento cadastrado.")
            return None

        id_equipamento = int(df.id_equipamento.values[0])

        # Recupera e exibe o objeto cadastrado
        novo_equipamento = self.busca_equipamento(
            oracle, id_equipamento
        )

        print("Equipamento cadastrado com sucesso!")
        print(novo_equipamento.to_string())

        return novo_equipamento

    def atualizar_equipamento(self) -> Equipamento:
        # Cria uma conexão com o banco que permite alteração
        oracle = OracleQueries(can_write=True)
        oracle.connect()

        # Lista os equipamentos cadastrados
        if not self.listar_equipamentos(oracle):
            return None

        # Solicita o ID do equipamento
        id_equipamento = self.ler_id(
            "ID do equipamento que deseja atualizar: "
        )

        if id_equipamento is None:
            return None

        # Verifica se o equipamento existe
        equipamento = self.busca_equipamento(
            oracle, id_equipamento
        )

        if equipamento is None:
            print(f"O equipamento de ID {id_equipamento} não existe.")
            return None

        print("Dados atuais:")
        print(equipamento.to_string())

        print(
            "Informe os novos dados. "
            "Deixe em branco para manter o valor atual."
        )

        # Permite manter os dados atuais
        nome = (
            input(f"Nome [{equipamento.get_nome()}]: ").strip()
            or equipamento.get_nome()
        )

        modelo = (
            input(f"Modelo [{equipamento.get_modelo()}]: ").strip()
            or equipamento.get_modelo()
        )

        numero_serie = (
            input(
                f"Número de série [{equipamento.get_numero_serie()}]: "
            ).strip()
            or equipamento.get_numero_serie()
        )

        data_atual = equipamento.get_data_aquisicao()

        data_aquisicao = input(
            f"Data de aquisição [{data_atual}] (DD/MM/AAAA): "
        ).strip()

        if data_aquisicao == "":
            data_aquisicao = data_atual
        else:
            data_aquisicao = self.validar_data(data_aquisicao)

            if data_aquisicao is None:
                return None

        # Permite alterar o fornecedor
        controller_fornecedor = Controller_Fornecedor()

        print("Fornecedores disponíveis:")

        if not controller_fornecedor.listar_fornecedores(oracle):
            return None

        entrada_fornecedor = input(
            f"ID do fornecedor "
            f"[{equipamento.get_fornecedor().get_id_fornecedor()}]: "
        ).strip()

        if entrada_fornecedor == "":
            fornecedor = equipamento.get_fornecedor()
        else:
            if not entrada_fornecedor.isdigit():
                print("ID do fornecedor inválido.")
                return None

            id_fornecedor = int(entrada_fornecedor)

            fornecedor = controller_fornecedor.busca_fornecedor(
                oracle, id_fornecedor
            )

            if fornecedor is None:
                print(f"O fornecedor de ID {id_fornecedor} não existe.")
                return None

        # Impede que o número de série pertença a outro equipamento
        if numero_serie != equipamento.get_numero_serie():
            if self.verifica_numero_serie_cadastrado(
                oracle, numero_serie
            ):
                print(
                    f"O número de série {numero_serie} "
                    "já pertence a outro equipamento."
                )
                return None

        # Atualiza o registro no banco
        oracle.write(
            "UPDATE equipamentos SET "
            f"id_fornecedor = {fornecedor.get_id_fornecedor()}, "
            f"nome = '{self.sql_texto(nome)}', "
            f"modelo = '{self.sql_texto(modelo)}', "
            f"numero_serie = '{self.sql_texto(numero_serie)}', "
            f"data_aquisicao = "
            f"TO_DATE('{data_aquisicao}', 'DD/MM/YYYY') "
            f"WHERE id_equipamento = {id_equipamento}"
        )

        # Recupera e exibe o registro atualizado
        equipamento_atualizado = self.busca_equipamento(
            oracle, id_equipamento
        )

        print("Equipamento atualizado com sucesso!")
        print(equipamento_atualizado.to_string())

        return equipamento_atualizado

    def excluir_equipamento(self):
        # Cria uma conexão com o banco que permite alteração
        oracle = OracleQueries(can_write=True)
        oracle.connect()

        # Lista os equipamentos disponíveis
        if not self.listar_equipamentos(oracle):
            return

        # Solicita o ID do equipamento
        id_equipamento = self.ler_id(
            "ID do equipamento que deseja excluir: "
        )

        if id_equipamento is None:
            return

        # Verifica se o equipamento existe
        equipamento = self.busca_equipamento(
            oracle, id_equipamento
        )

        if equipamento is None:
            print(f"O equipamento de ID {id_equipamento} não existe.")
            return

        # Confirma a exclusão
        print(equipamento.to_string())

        confirmacao = input(
            "Tem certeza que deseja excluir este equipamento? (S/N): "
        ).strip().upper()

        if confirmacao != "S":
            print("Exclusão cancelada.")
            return False

        # Verifica se existem manutenções relacionadas
        df = oracle.sqlToDataFrame(
            "SELECT COUNT(1) AS total FROM manutencoes "
            f"WHERE id_equipamento = {id_equipamento}"
        )

        total_manutencoes = int(df.total.values[0])

        if total_manutencoes > 0:
            print(
                f"Este equipamento possui {total_manutencoes} "
                "manutenção(ões) cadastrada(s)."
            )

            resposta = input(
                "Deseja excluir também as manutenções deste "
                "equipamento? (S/N): "
            ).strip().upper()

            if resposta != "S":
                print(
                    "O equipamento não pode ser excluído "
                    "enquanto possuir manutenções."
                )
                return False

            # Remove primeiro as manutenções, que são os registros filhos
            oracle.write(
                "DELETE FROM manutencoes "
                f"WHERE id_equipamento = {id_equipamento}"
            )

        # Remove o equipamento
        oracle.write(
            "DELETE FROM equipamentos "
            f"WHERE id_equipamento = {id_equipamento}"
        )

        print("Equipamento removido com sucesso!")
        print(equipamento.to_string())
        return True

    def listar_equipamentos(self, oracle: OracleQueries) -> bool:
        # Exibe os equipamentos com seus fornecedores
        df = oracle.sqlToDataFrame(
            "SELECT e.id_equipamento, e.nome, e.modelo, "
            "e.numero_serie, f.nome AS fornecedor "
            "FROM equipamentos e "
            "INNER JOIN fornecedores f "
            "ON e.id_fornecedor = f.id_fornecedor "
            "ORDER BY e.id_equipamento"
        )

        if df.empty:
            print("Nenhum equipamento cadastrado.")
            return False

        print(df.to_string(index=False))
        return True

    def busca_equipamento(
        self, oracle: OracleQueries, id_equipamento: int
    ) -> Equipamento:
        # Retorna um objeto Equipamento ou None se não existir
        df = oracle.sqlToDataFrame(
            "SELECT e.id_equipamento, e.id_fornecedor, "
            "e.nome, e.modelo, e.numero_serie, "
            "TO_CHAR(e.data_aquisicao, 'DD/MM/YYYY') "
            "AS data_aquisicao "
            "FROM equipamentos e "
            f"WHERE e.id_equipamento = {id_equipamento}"
        )

        if df.empty:
            return None

        # Recupera o objeto Fornecedor associado ao equipamento
        controller_fornecedor = Controller_Fornecedor()

        fornecedor = controller_fornecedor.busca_fornecedor(
            oracle, int(df.id_fornecedor.values[0])
        )

        if fornecedor is None:
            return None

        return Equipamento(
            int(df.id_equipamento.values[0]),
            fornecedor,
            df.nome.values[0],
            df.modelo.values[0],
            df.numero_serie.values[0],
            df.data_aquisicao.values[0]
        )

    def verifica_numero_serie_cadastrado(
        self, oracle: OracleQueries, numero_serie: str
    ) -> bool:
        # Verifica se o número de série já existe
        df = oracle.sqlToDataFrame(
            "SELECT id_equipamento FROM equipamentos "
            f"WHERE numero_serie = '{self.sql_texto(numero_serie)}'"
        )

        return not df.empty

    def ler_id(self, mensagem: str) -> int:
        # Lê um ID digitado pelo usuário
        valor = input(mensagem).strip()

        if not valor.isdigit():
            print("ID inválido. Digite apenas números.")
            return None

        return int(valor)

    def ler_texto(self, mensagem: str) -> str:
        # Lê um texto obrigatório
        valor = input(mensagem).strip()

        while valor == "":
            print("Este campo é obrigatório.")
            valor = input(mensagem).strip()

        return valor

    def ler_data(self, mensagem: str) -> str:
        # Lê e valida uma data no formato DD/MM/AAAA
        valor = input(mensagem).strip()

        return self.validar_data(valor)

    def validar_data(self, valor: str) -> str:
        # Verifica se a data é válida
        from datetime import datetime

        try:
            data = datetime.strptime(valor, "%d/%m/%Y")
            return data.strftime("%d/%m/%Y")
        except ValueError:
            print("Data inválida. Utilize o formato DD/MM/AAAA.")
            return None

    def sql_texto(self, valor: str) -> str:
        # Duplica aspas simples para não quebrar o comando SQL
        return valor.replace("'", "''")
