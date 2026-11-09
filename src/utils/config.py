MENU_PRINCIPAL = """Menu Principal
1 - Relatórios
2 - Inserir Documentos
3 - Atualizar Documentos
4 - Remover Documentos
5 - Sair
"""

MENU_RELATORIOS = """Relatórios
1 - Custo Total de Manutenções por Equipamento
2 - Manutenções com Equipamento e Fornecedor
0 - Voltar
"""

MENU_ENTIDADES = """Entidades
1 - FORNECEDORES
2 - EQUIPAMENTOS
3 - MANUTENÇÕES
0 - Voltar
"""

# Consulta de contagem de registros por tabela
QUERY_COUNT = 'select count(1) as total_{tabela} from {tabela}'

def clear_console(wait_time:int=3):
    '''
       Esse método limpa a tela após alguns segundos
       wait_time: argumento de entrada que indica o tempo de espera
    '''
    import os
    from time import sleep
    sleep(wait_time)
    os.system("clear")