from datetime import datetime

import pandas as pd

from model.equipamentos import Equipamento
from controller.controller_fornecedor import Controller_Fornecedor
from conexion.mongo_queries import MongoQueries


class Controller_Equipamento:

    def __init__(self):
        pass

    def inserir_equipamento(self) -> Equipamento:
        # Cria uma nova conexão com o MongoDB
        mongo = MongoQueries()
        mongo.connect()
        try:
            # Lista os fornecedores disponíveis
            controller_fornecedor = Controller_Fornecedor()

            if not controller_fornecedor.listar_fornecedores(mongo):
                print("Cadastre um fornecedor antes de inserir equipamentos.")
                return None

            # Solicita o ID do fornecedor e verifica se existe
            id_fornecedor = controller_fornecedor.ler_id(
                "ID do fornecedor do equipamento: "
            )

            if id_fornecedor is None:
                return None

            fornecedor = controller_fornecedor.busca_fornecedor(
                mongo, id_fornecedor
            )

            if fornecedor is None:
                print(f"O fornecedor de ID {id_fornecedor} não existe.")
                return None

            # Solicita os dados do equipamento
            nome = self.ler_texto("Nome do equipamento: ")
            modelo = self.ler_texto("Modelo: ")
            numero_serie = self.ler_texto("Número de série: ")

            # Verifica se o número de série já está cadastrado
            if self.verifica_numero_serie_cadastrado(mongo, numero_serie):
                print(f"O número de série {numero_serie} já está cadastrado.")
                return None

            # Solicita e valida a data de aquisição
            data_aquisicao = self.ler_data("Data de aquisição (DD/MM/AAAA): ")

            if data_aquisicao is None:
                return None

            # Gera o próximo ID (o MongoDB não tem sequence) e insere o documento,
            # guardando o id_fornecedor como referência ao fornecedor
            id_equipamento = mongo.proximo_id("equipamentos", "id_equipamento")

            mongo.db["equipamentos"].insert_one({
                "id_equipamento": id_equipamento,
                "id_fornecedor": id_fornecedor,
                "nome": nome,
                "modelo": modelo,
                "numero_serie": numero_serie,
                "data_aquisicao": self.para_datetime(data_aquisicao)
            })

            # Recupera e exibe o documento cadastrado
            novo_equipamento = self.busca_equipamento(mongo, id_equipamento)

            print("Equipamento cadastrado com sucesso!")
            print(novo_equipamento.to_string())

            return novo_equipamento
        finally:
            mongo.close()

    def atualizar_equipamento(self) -> Equipamento:
        # Cria uma nova conexão com o MongoDB
        mongo = MongoQueries()
        mongo.connect()
        try:
            # Lista os equipamentos cadastrados
            if not self.listar_equipamentos(mongo):
                return None

            # Solicita o ID do equipamento
            id_equipamento = self.ler_id(
                "ID do equipamento que deseja atualizar: "
            )

            if id_equipamento is None:
                return None

            # Verifica se o equipamento existe
            equipamento = self.busca_equipamento(mongo, id_equipamento)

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

            if not controller_fornecedor.listar_fornecedores(mongo):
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
                    mongo, id_fornecedor
                )

                if fornecedor is None:
                    print(f"O fornecedor de ID {id_fornecedor} não existe.")
                    return None

            # Impede que o número de série pertença a outro equipamento
            if numero_serie != equipamento.get_numero_serie():
                if self.verifica_numero_serie_cadastrado(mongo, numero_serie):
                    print(
                        f"O número de série {numero_serie} "
                        "já pertence a outro equipamento."
                    )
                    return None

            # Atualiza o documento ($set altera só os campos informados)
            mongo.db["equipamentos"].update_one(
                {"id_equipamento": id_equipamento},
                {"$set": {
                    "id_fornecedor": fornecedor.get_id_fornecedor(),
                    "nome": nome,
                    "modelo": modelo,
                    "numero_serie": numero_serie,
                    "data_aquisicao": self.para_datetime(data_aquisicao)
                }}
            )

            # Recupera e exibe o documento atualizado
            equipamento_atualizado = self.busca_equipamento(
                mongo, id_equipamento
            )

            print("Equipamento atualizado com sucesso!")
            print(equipamento_atualizado.to_string())

            return equipamento_atualizado
        finally:
            mongo.close()

    def excluir_equipamento(self):
        # Cria uma nova conexão com o MongoDB
        mongo = MongoQueries()
        mongo.connect()
        try:
            # Lista os equipamentos disponíveis
            if not self.listar_equipamentos(mongo):
                return

            # Solicita o ID do equipamento
            id_equipamento = self.ler_id(
                "ID do equipamento que deseja excluir: "
            )

            if id_equipamento is None:
                return

            # Verifica se o equipamento existe
            equipamento = self.busca_equipamento(mongo, id_equipamento)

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

            # Verifica se existem manutenções que referenciam o equipamento
            # (o MongoDB não faz essa verificação sozinho, como a FK do Oracle)
            total_manutencoes = mongo.db["manutencoes"].count_documents(
                {"id_equipamento": id_equipamento}
            )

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

                # Remove primeiro as manutenções, que são os documentos filhos
                mongo.db["manutencoes"].delete_many(
                    {"id_equipamento": id_equipamento}
                )

            # Remove o equipamento
            mongo.db["equipamentos"].delete_one(
                {"id_equipamento": id_equipamento}
            )

            print("Equipamento removido com sucesso!")
            print(equipamento.to_string())
            return True
        finally:
            mongo.close()

    def listar_equipamentos(self, mongo: MongoQueries) -> bool:
        # Exibe os equipamentos com o nome do fornecedor ($lookup busca
        # o fornecedor pelo id_fornecedor, como o JOIN do SQL)
        documentos = list(mongo.db["equipamentos"].aggregate([
            {"$lookup": {
                "from": "fornecedores",
                "localField": "id_fornecedor",
                "foreignField": "id_fornecedor",
                "as": "fornecedor"
            }},
            {"$project": {
                "_id": 0,
                "id_equipamento": 1,
                "nome": 1,
                "modelo": 1,
                "numero_serie": 1,
                "fornecedor": {"$arrayElemAt": ["$fornecedor.nome", 0]}
            }},
            {"$sort": {"id_equipamento": 1}}
        ]))

        if not documentos:
            print("Nenhum equipamento cadastrado.")
            return False

        df = pd.DataFrame(
            documentos,
            columns=["id_equipamento", "nome", "modelo",
                     "numero_serie", "fornecedor"]
        )
        print(df.to_string(index=False))
        return True

    def busca_equipamento(
        self, mongo: MongoQueries, id_equipamento: int
    ) -> Equipamento:
        # Retorna um objeto Equipamento ou None se não existir
        doc = mongo.db["equipamentos"].find_one(
            {"id_equipamento": id_equipamento}
        )

        if doc is None:
            return None

        # Recupera o objeto Fornecedor associado ao equipamento
        controller_fornecedor = Controller_Fornecedor()

        fornecedor = controller_fornecedor.busca_fornecedor(
            mongo, int(doc["id_fornecedor"])
        )

        if fornecedor is None:
            return None

        return Equipamento(
            int(doc["id_equipamento"]),
            fornecedor,
            doc["nome"],
            doc["modelo"],
            doc["numero_serie"],
            self.formatar_data(doc["data_aquisicao"])
        )

    def verifica_numero_serie_cadastrado(
        self, mongo: MongoQueries, numero_serie: str
    ) -> bool:
        # Retorna True se já existir um equipamento com esse número de série
        return mongo.db["equipamentos"].find_one(
            {"numero_serie": numero_serie}
        ) is not None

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
        try:
            data = datetime.strptime(valor, "%d/%m/%Y")
            return data.strftime("%d/%m/%Y")
        except ValueError:
            print("Data inválida. Utilize o formato DD/MM/AAAA.")
            return None

    def para_datetime(self, valor: str) -> datetime:
        # Converte DD/MM/AAAA para datetime, o mesmo tipo gravado pela migração
        return datetime.strptime(valor, "%d/%m/%Y")

    def formatar_data(self, valor) -> str:
        # Converte a data do documento para DD/MM/AAAA
        if isinstance(valor, datetime):
            return valor.strftime("%d/%m/%Y")
        return str(valor)
