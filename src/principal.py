from pymongo.errors import PyMongoError

from utils import config
from utils.splash_screen import SplashScreen
from reports.relatorios import Relatorio
from controller.controller_fornecedor import Controller_Fornecedor
from controller.controller_equipamento import Controller_Equipamento
from controller.controller_manutencao import Controller_Manutencao


tela_inicial = SplashScreen()
relatorio = Relatorio()
ctrl_fornecedor = Controller_Fornecedor()
ctrl_equipamento = Controller_Equipamento()
ctrl_manutencao = Controller_Manutencao()


def reports(opcao_relatorio=0):
    if opcao_relatorio == 1:
        return relatorio.get_relatorio_custo_por_equipamento()
    if opcao_relatorio == 2:
        return relatorio.get_relatorio_manutencoes()


def inserir(opcao_inserir=0):
    if opcao_inserir == 1:
        return ctrl_fornecedor.inserir_fornecedor()
    if opcao_inserir == 2:
        return ctrl_equipamento.inserir_equipamento()
    if opcao_inserir == 3:
        return ctrl_manutencao.inserir_manutencao()


def atualizar(opcao_atualizar=0):
    if opcao_atualizar == 1:
        return ctrl_fornecedor.atualizar_fornecedor()
    if opcao_atualizar == 2:
        return ctrl_equipamento.atualizar_equipamento()
    if opcao_atualizar == 3:
        return ctrl_manutencao.atualizar_manutencao()


def excluir(opcao_excluir=0):
    if opcao_excluir == 1:
        return ctrl_fornecedor.excluir_fornecedor()
    if opcao_excluir == 2:
        return ctrl_equipamento.excluir_equipamento()
    if opcao_excluir == 3:
        return ctrl_manutencao.excluir_manutencao()


def ler_opcao(mensagem, permitidas):
    while True:
        entrada = input(mensagem).strip()
        if entrada in {str(opcao) for opcao in permitidas}:
            return int(entrada)
        print("Opção inválida. Escolha uma das opções do menu.")


def deseja_repetir(acao):
    while True:
        resposta = input(f"Deseja {acao} mais algum registro? (S/N): ").strip().lower()
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("Resposta inválida. Informe S ou N.")


def executar_com_tratamento(operacao, opcao):
    try:
        return operacao(opcao)
    except (ValueError, RuntimeError) as erro:
        print(str(erro))
    except PyMongoError:
        print("Não foi possível concluir a operação no MongoDB. Verifique a conexão e os dados informados.")


def mostrar_splash():
    try:
        print(tela_inicial.get_updated_screen())
    except (PyMongoError, RuntimeError):
        print("Não foi possível consultar as contagens. Confira a configuração e a conexão MongoDB.")


def submenu_operacoes(opcao):
    operacao, acao = {2: (inserir, "inserir"), 3: (atualizar, "atualizar"), 4: (excluir, "remover")}[opcao]
    while True:
        print(config.MENU_ENTIDADES)
        entidade = ler_opcao("Escolha uma entidade [0-3]: ", range(4))
        if entidade == 0:
            return
        resultado = executar_com_tratamento(operacao, entidade)
        # Cancelar a confirmação de remoção devolve ao menu principal (edital 6.c.5).
        if opcao == 4 and resultado is False:
            return
        if not deseja_repetir(acao):
            return


def run():
    try:
        mostrar_splash()
        while True:
            print(config.MENU_PRINCIPAL)
            opcao = ler_opcao("Escolha uma opção [1-5]: ", range(1, 6))
            if opcao == 1:
                while True:
                    print(config.MENU_RELATORIOS)
                    escolha = ler_opcao("Escolha um relatório [0-2]: ", range(3))
                    if escolha == 0:
                        break
                    executar_com_tratamento(reports, escolha)
            elif opcao in (2, 3, 4):
                submenu_operacoes(opcao)
            elif opcao == 5:
                mostrar_splash()
                print("Obrigado por utilizar o nosso sistema.")
                return
    except (EOFError, KeyboardInterrupt):
        print("\nAplicação encerrada.")


if __name__ == "__main__":
    run()
