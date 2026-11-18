"""Operações de tela das manutenções, usadas pela controladora e pelo menu principal."""

from datetime import datetime

from controller.controller_manutencao import ErroManutencao
from model.manutencoes import Manutencao


def listar_manutencoes(controller, saida=print):
    manutencoes = controller.listar()
    if not manutencoes:
        saida("Nenhuma manutenção cadastrada.")
    for manutencao in manutencoes:
        saida(manutencao.to_string())
    return bool(manutencoes)


def ler_dados(controller, entrada, id_manutencao=None):
    if not controller.listar_equipamentos():
        return None
    equipamento = controller.carregar_equipamento(int(entrada("ID do equipamento: ")))
    data = datetime.strptime(entrada("Data (DD/MM/AAAA): "), "%d/%m/%Y").date()
    tipo = entrada("Tipo de manutenção: ")
    status = entrada("Status: ")
    descricao = entrada("Descrição: ")
    custo = entrada("Custo (ex.: 280,50): ").strip().replace(",", ".")
    return Manutencao(equipamento, data, tipo, status, descricao, custo, id_manutencao)


def inserir_manutencao(controller, entrada=None, saida=print):
    entrada = entrada or input
    manutencao = ler_dados(controller, entrada)
    if manutencao is None:
        return None
    id_manutencao = controller.inserir(manutencao)
    saida(f"Manutenção inserida com ID {id_manutencao}.")
    saida(manutencao.to_string())
    return manutencao


def atualizar_manutencao(controller, entrada=None, saida=print):
    entrada = entrada or input
    if not listar_manutencoes(controller, saida):
        return None
    id_manutencao = int(entrada("ID da manutenção: "))
    atual = controller.buscar_por_id(id_manutencao)
    if atual is None:
        saida("Manutenção não encontrada.")
        return None
    saida(atual.to_string())
    saida("Informe os novos dados de todos os campos:")
    novos_dados = ler_dados(controller, entrada, id_manutencao)
    if novos_dados is None:
        return None
    if controller.atualizar(novos_dados):
        atualizada = controller.buscar_por_id(id_manutencao)
        saida("Manutenção atualizada.")
        if atualizada is not None:
            saida(atualizada.to_string())
        return atualizada
    saida("Manutenção não encontrada.")
    return None


def excluir_manutencao(controller, entrada=None, saida=print):
    entrada = entrada or input
    if not listar_manutencoes(controller, saida):
        return None
    id_manutencao = int(entrada("ID da manutenção: "))
    atual = controller.buscar_por_id(id_manutencao)
    if atual is None:
        saida("Manutenção não encontrada.")
        return None
    saida(atual.to_string())
    if entrada("Confirma a exclusão? (s/N): ").strip().lower() != "s":
        saida("Exclusão cancelada.")
        return False
    removeu = controller.remover(id_manutencao)
    saida("Manutenção removida." if removeu else "Manutenção não encontrada.")
    return removeu


def executar_menu(controller, entrada=None, saida=print):
    entrada = entrada or input
    operacoes = {"2": inserir_manutencao, "3": atualizar_manutencao, "4": excluir_manutencao}
    while True:
        saida("\nManutenções — 1 Consultar | 2 Inserir | 3 Atualizar | 4 Remover | 0 Voltar")
        try:
            opcao = entrada("Opção: ").strip()
            if opcao == "0":
                return
            if opcao == "1":
                listar_manutencoes(controller, saida)
            elif opcao in operacoes:
                operacoes[opcao](controller, entrada, saida)
            else:
                saida("Opção inválida.")
        except (ValueError, ErroManutencao, RuntimeError) as erro:
            saida(str(erro))
        except (EOFError, KeyboardInterrupt):
            saida("Retornando do menu de manutenções.")
            return
