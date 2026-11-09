from model.fornecedores import Fornecedor
from conexion.oracle_queries import OracleQueries

class Controller_Fornecedor:
    def __init__(self):
        pass

    def inserir_fornecedor(self) -> Fornecedor:
        # Cria uma nova conexão com o banco que permite alteração
        oracle = OracleQueries(can_write=True)
        oracle.connect()

        # Solicita o CNPJ e verifica se já está cadastrado
        cnpj = input("CNPJ (somente os 14 números): ").strip()
        if not (cnpj.isdigit() and len(cnpj) == 14):
            print("CNPJ inválido. Informe exatamente 14 números.")
            return None
        if self.verifica_cnpj_cadastrado(oracle, cnpj):
            print(f"O CNPJ {cnpj} já está cadastrado.")
            return None

        # Solicita os demais atributos
        nome = self.ler_texto("Nome: ")
        telefone = self.ler_texto("Telefone: ")
        email = self.ler_texto("E-mail: ")

        # Insere o novo fornecedor, usando a sequence para gerar o ID
        oracle.write(f"insert into fornecedores (id_fornecedor, nome, cnpj, telefone, email) "
                     f"values (seq_fornecedores.nextval, '{nome}', '{cnpj}', '{telefone}', '{email}')")

        # Recupera o fornecedor recém-criado pelo CNPJ (que é único)
        df = oracle.sqlToDataFrame(f"select id_fornecedor from fornecedores where cnpj = '{cnpj}'")
        novo_fornecedor = self.busca_fornecedor(oracle, int(df.id_fornecedor.values[0]))

        print("Fornecedor cadastrado com sucesso!")
        print(novo_fornecedor.to_string())
        return novo_fornecedor

    def atualizar_fornecedor(self) -> Fornecedor:
        # Cria uma nova conexão com o banco que permite alteração
        oracle = OracleQueries(can_write=True)
        oracle.connect()

        # Lista os fornecedores e pede o ID do que será alterado
        if not self.listar_fornecedores(oracle):
            return None
        id_fornecedor = self.ler_id("ID do fornecedor que deseja atualizar: ")
        if id_fornecedor is None:
            return None

        # Verifica se o fornecedor existe
        fornecedor = self.busca_fornecedor(oracle, id_fornecedor)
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
        if cnpj != fornecedor.get_cnpj() and self.verifica_cnpj_cadastrado(oracle, cnpj):
            print(f"O CNPJ {cnpj} já pertence a outro fornecedor.")
            return None

        # Atualiza o registro
        oracle.write(f"update fornecedores set nome = '{self.sql_texto(nome)}', cnpj = '{cnpj}', "
                     f"telefone = '{self.sql_texto(telefone)}', email = '{self.sql_texto(email)}' "
                     f"where id_fornecedor = {id_fornecedor}")

        # Exibe o registro atualizado
        fornecedor_atualizado = self.busca_fornecedor(oracle, id_fornecedor)
        print("Fornecedor atualizado com sucesso!")
        print(fornecedor_atualizado.to_string())
        return fornecedor_atualizado

    def excluir_fornecedor(self):
        # Cria uma nova conexão com o banco que permite alteração
        oracle = OracleQueries(can_write=True)
        oracle.connect()

        # Lista os fornecedores e pede o ID do que será excluído
        if not self.listar_fornecedores(oracle):
            return
        id_fornecedor = self.ler_id("ID do fornecedor que deseja excluir: ")
        if id_fornecedor is None:
            return

        # Verifica se o fornecedor existe
        fornecedor = self.busca_fornecedor(oracle, id_fornecedor)
        if fornecedor is None:
            print(f"O fornecedor de ID {id_fornecedor} não existe.")
            return

        # Confirma a exclusão
        print(fornecedor.to_string())
        confirmacao = input("Tem certeza que deseja excluir este fornecedor? (S/N): ").strip().upper()
        if confirmacao != "S":
            print("Exclusão cancelada.")
            return False

        # Verifica se o fornecedor é FK na tabela de equipamentos
        df = oracle.sqlToDataFrame(f"select count(1) as total from equipamentos where id_fornecedor = {id_fornecedor}")
        total_equipamentos = int(df.total.values[0])

        if total_equipamentos > 0:
            print(f"Este fornecedor possui {total_equipamentos} equipamento(s) cadastrado(s).")
            resposta = input("Deseja excluir também esses equipamentos e as manutenções deles? (S/N): ").strip().upper()
            if resposta != "S":
                print("O fornecedor não pode ser excluído enquanto tiver equipamentos cadastrados.")
                return False
            # Remove primeiro os registros filhos: manutenções e depois equipamentos
            oracle.write(f"delete from manutencoes where id_equipamento in "
                         f"(select id_equipamento from equipamentos where id_fornecedor = {id_fornecedor})")
            oracle.write(f"delete from equipamentos where id_fornecedor = {id_fornecedor}")

        # Remove o fornecedor
        oracle.write(f"delete from fornecedores where id_fornecedor = {id_fornecedor}")
        print("Fornecedor removido com sucesso!")
        print(fornecedor.to_string())
        return True

    def listar_fornecedores(self, oracle:OracleQueries) -> bool:
        # Exibe ID, nome e CNPJ de todos os fornecedores
        df = oracle.sqlToDataFrame("select id_fornecedor, nome, cnpj from fornecedores order by id_fornecedor")
        if df.empty:
            print("Nenhum fornecedor cadastrado.")
            return False
        print(df.to_string(index=False))
        return True

    def busca_fornecedor(self, oracle:OracleQueries, id_fornecedor:int) -> Fornecedor:
        # Retorna um objeto Fornecedor com os dados do banco, ou None se não existir
        df = oracle.sqlToDataFrame(f"select id_fornecedor, nome, cnpj, telefone, email "
                                   f"from fornecedores where id_fornecedor = {id_fornecedor}")
        if df.empty:
            return None
        return Fornecedor(int(df.id_fornecedor.values[0]),
                          df.nome.values[0],
                          df.cnpj.values[0],
                          df.telefone.values[0],
                          df.email.values[0])

    def verifica_cnpj_cadastrado(self, oracle:OracleQueries, cnpj:str) -> bool:
        # Retorna True se já existir um fornecedor com esse CNPJ
        df = oracle.sqlToDataFrame(f"select id_fornecedor from fornecedores where cnpj = '{cnpj}'")
        return not df.empty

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
        return self.sql_texto(valor)

    def sql_texto(self, valor:str) -> str:
        # Duplica aspas simples para não quebrar o comando SQL (ex.: D'Ávila)
        return valor.replace("'", "''")