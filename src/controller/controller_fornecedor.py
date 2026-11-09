import pandas as pd

from model.fornecedores import Fornecedor
from conexion.mongo_queries import MongoQueries

class Controller_Fornecedor:
    def __init__(self):
        pass

    def inserir_fornecedor(self) -> Fornecedor:
        # Cria uma nova conexão com o MongoDB
        mongo = MongoQueries()
        mongo.connect()
        try:
            # Solicita o CNPJ e verifica se já está cadastrado
            cnpj = input("CNPJ (somente os 14 números): ").strip()
            if not (cnpj.isdigit() and len(cnpj) == 14):
                print("CNPJ inválido. Informe exatamente 14 números.")
                return None
            if self.verifica_cnpj_cadastrado(mongo, cnpj):
                print(f"O CNPJ {cnpj} já está cadastrado.")
                return None

            # Solicita os demais atributos
            nome = self.ler_texto("Nome: ")
            telefone = self.ler_texto("Telefone: ")
            email = self.ler_texto("E-mail: ")

            # Gera o próximo ID (o MongoDB não tem sequence) e insere o documento
            id_fornecedor = mongo.proximo_id("fornecedores", "id_fornecedor")
            mongo.db["fornecedores"].insert_one({
                "id_fornecedor": id_fornecedor,
                "nome": nome,
                "cnpj": cnpj,
                "telefone": telefone,
                "email": email
            })

            # Recupera o fornecedor recém-criado e exibe
            novo_fornecedor = self.busca_fornecedor(mongo, id_fornecedor)
            print("Fornecedor cadastrado com sucesso!")
            print(novo_fornecedor.to_string())
            return novo_fornecedor
        finally:
            mongo.close()

    def atualizar_fornecedor(self) -> Fornecedor:
        # Cria uma nova conexão com o MongoDB
        mongo = MongoQueries()
        mongo.connect()
        try:
            # Lista os fornecedores e pede o ID do que será alterado
            if not self.listar_fornecedores(mongo):
                return None
            id_fornecedor = self.ler_id("ID do fornecedor que deseja atualizar: ")
            if id_fornecedor is None:
                return None

            # Verifica se o fornecedor existe
            fornecedor = self.busca_fornecedor(mongo, id_fornecedor)
            if fornecedor is None:
                print(f"O fornecedor de ID {id_fornecedor} não existe.")
                return None

            print("Dados atuais:")
            print(fornecedor.to_string())
            print("Informe os novos dados (deixe em branco para manter o valor atual).")

            # Solicita os novos valores; se ficar em branco, mantém o atual
            nome = input(f"Nome [{fornecedor.get_nome()}]: ").strip() or fornecedor.get_nome()
            cnpj = input(f"CNPJ [{fornecedor.get_cnpj()}]: ").strip() or fornecedor.get_cnpj()
            telefone = input(f"Telefone [{fornecedor.get_telefone()}]: ").strip() or fornecedor.get_telefone()
            email = input(f"E-mail [{fornecedor.get_email()}]: ").strip() or fornecedor.get_email()

            # Valida o CNPJ e impede que fique igual ao de outro fornecedor
            if not (cnpj.isdigit() and len(cnpj) == 14):
                print("CNPJ inválido. Informe exatamente 14 números.")
                return None
            if cnpj != fornecedor.get_cnpj() and self.verifica_cnpj_cadastrado(mongo, cnpj):
                print(f"O CNPJ {cnpj} já pertence a outro fornecedor.")
                return None

            # Atualiza o documento ($set altera só os campos informados)
            mongo.db["fornecedores"].update_one(
                {"id_fornecedor": id_fornecedor},
                {"$set": {"nome": nome, "cnpj": cnpj, "telefone": telefone, "email": email}}
            )

            # Exibe o documento atualizado
            fornecedor_atualizado = self.busca_fornecedor(mongo, id_fornecedor)
            print("Fornecedor atualizado com sucesso!")
            print(fornecedor_atualizado.to_string())
            return fornecedor_atualizado
        finally:
            mongo.close()

    def excluir_fornecedor(self):
        # Cria uma nova conexão com o MongoDB
        mongo = MongoQueries()
        mongo.connect()
        try:
            # Lista os fornecedores e pede o ID do que será excluído
            if not self.listar_fornecedores(mongo):
                return
            id_fornecedor = self.ler_id("ID do fornecedor que deseja excluir: ")
            if id_fornecedor is None:
                return

            # Verifica se o fornecedor existe
            fornecedor = self.busca_fornecedor(mongo, id_fornecedor)
            if fornecedor is None:
                print(f"O fornecedor de ID {id_fornecedor} não existe.")
                return

            # Confirma a exclusão
            print(fornecedor.to_string())
            confirmacao = input("Tem certeza que deseja excluir este fornecedor? (S/N): ").strip().upper()
            if confirmacao != "S":
                print("Exclusão cancelada.")
                return False

            # Verifica se o fornecedor é referenciado na coleção de equipamentos
            # (o MongoDB não faz essa verificação sozinho, como a FK do Oracle)
            total_equipamentos = mongo.db["equipamentos"].count_documents({"id_fornecedor": id_fornecedor})

            if total_equipamentos > 0:
                print(f"Este fornecedor possui {total_equipamentos} equipamento(s) cadastrado(s).")
                resposta = input("Deseja excluir também esses equipamentos e as manutenções deles? (S/N): ").strip().upper()
                if resposta != "S":
                    print("O fornecedor não pode ser excluído enquanto tiver equipamentos cadastrados.")
                    return False
                # Remove primeiro os documentos filhos: manutenções e depois equipamentos
                ids_equipamentos = [doc["id_equipamento"] for doc in
                                    mongo.db["equipamentos"].find({"id_fornecedor": id_fornecedor}, {"id_equipamento": 1})]
                mongo.db["manutencoes"].delete_many({"id_equipamento": {"$in": ids_equipamentos}})
                mongo.db["equipamentos"].delete_many({"id_fornecedor": id_fornecedor})

            # Remove o fornecedor
            mongo.db["fornecedores"].delete_one({"id_fornecedor": id_fornecedor})
            print("Fornecedor removido com sucesso!")
            print(fornecedor.to_string())
            return True
        finally:
            mongo.close()

    def listar_fornecedores(self, mongo:MongoQueries) -> bool:
        # Exibe ID, nome e CNPJ de todos os fornecedores, ordenados pelo ID
        documentos = list(mongo.db["fornecedores"].find(
            {}, {"_id": 0, "id_fornecedor": 1, "nome": 1, "cnpj": 1}
        ).sort("id_fornecedor", 1))
        if not documentos:
            print("Nenhum fornecedor cadastrado.")
            return False
        df = pd.DataFrame(documentos, columns=["id_fornecedor", "nome", "cnpj"])
        print(df.to_string(index=False))
        return True

    def busca_fornecedor(self, mongo:MongoQueries, id_fornecedor:int) -> Fornecedor:
        # Retorna um objeto Fornecedor com os dados do banco, ou None se não existir
        doc = mongo.db["fornecedores"].find_one({"id_fornecedor": id_fornecedor})
        if doc is None:
            return None
        return Fornecedor(int(doc["id_fornecedor"]),
                          doc["nome"],
                          doc["cnpj"],
                          doc["telefone"],
                          doc["email"])

    def verifica_cnpj_cadastrado(self, mongo:MongoQueries, cnpj:str) -> bool:
        # Retorna True se já existir um fornecedor com esse CNPJ
        return mongo.db["fornecedores"].find_one({"cnpj": cnpj}) is not None

    def ler_id(self, mensagem:str) -> int:
        # Lê um ID digitado pelo usuário, aceitando somente números
        valor = input(mensagem).strip()
        if not valor.isdigit():
            print("ID inválido. Digite apenas números.")
            return None
        return int(valor)

    def ler_texto(self, mensagem:str) -> str:
        # Lê um texto obrigatório (não pode ficar vazio)
        valor = input(mensagem).strip()
        while valor == "":
            print("Este campo é obrigatório.")
            valor = input(mensagem).strip()
        return valor