"""Preparo aditivo da C3; leitura do Oracle local sem alterar usuários ou senhas."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from conexion.mongo_queries import MongoQueries, ler_env

COLUNAS = {
    'fornecedores': ('id_fornecedor', 'nome', 'cnpj', 'telefone', 'email'),
    'equipamentos': ('id_equipamento', 'id_fornecedor', 'nome', 'modelo', 'numero_serie', 'data_aquisicao'),
    'manutencoes': ('id_manutencao', 'id_equipamento', 'data_manutencao', 'tipo_manutencao', 'status', 'descricao', 'custo'),
}
INDICES = {'fornecedores': ('id_fornecedor', 'cnpj'),
           'equipamentos': ('id_equipamento', 'numero_serie'),
           'manutencoes': ('id_manutencao',)}


def identificador(nome):
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_$#]{0,127}', nome):
        raise RuntimeError('Identificador Oracle fora do formato esperado.')
    return '"' + nome + '"'


def executar_oracle(comandos, executar):
    partes = ['set heading off feedback off pagesize 0 linesize 32767',
              'set trimspool on long 1000000 longchunksize 32767',
              'set echo off verify off tab off',
              'whenever sqlerror exit failure',
              'alter session set container=XEPDB1;', *comandos, 'exit;']
    for tentativa in range(30):
        resultado = executar(
            ['docker', 'exec', '-i', '--user', 'oracle', 'database_services-oracle-1',
             'sqlplus', '-s', '/', 'as', 'sysdba'],
            input='\n'.join(partes) + '\n', text=True, capture_output=True, timeout=90)
        if any(codigo in resultado.stdout for codigo in
               ('ORA-01033', 'ORA-01034', 'ORA-01109', 'ORA-01012')) and tentativa < 29:
            time.sleep(2)
            continue
        break
    saida = resultado.stdout
    if resultado.returncode or 'ORA-' in saida or 'SP2-' in saida:
        codigo = re.search(r'(?:ORA|SP2)-\d+', saida)
        detalhe = ' (' + codigo.group() + ')' if codigo else ''
        raise RuntimeError('A leitura local do Oracle não terminou' + detalhe +
                           '. Nenhuma carga foi iniciada no MongoDB.')
    return saida


def secao(saida, nome):
    inicio, fim = 'C3_INICIO_' + nome, 'C3_FIM_' + nome
    if saida.count(inicio) != 1 or saida.count(fim) != 1:
        raise RuntimeError('Saída incompleta do Oracle; carga cancelada.')
    return [linha.strip() for linha in saida.split(inicio, 1)[1].split(fim, 1)[0].splitlines()
            if linha.strip()]


def descobrir_origem(executar, preferido=None):
    # Os nomes das tabelas, isoladamente, não comprovam que o esquema é o da C2.
    saida = executar_oracle([
        'prompt C3_INICIO_colunas',
        "SELECT owner || '|' || table_name || '|' || column_name FROM dba_tab_columns "
        "WHERE LOWER(table_name) IN ('fornecedores','equipamentos','manutencoes') "
        'ORDER BY owner, table_name, column_id;',
        'prompt C3_FIM_colunas'], executar)
    esquemas = {}
    for linha in secao(saida, 'colunas'):
        dono, tabela, coluna = linha.split('|')
        if dono in {'SYS', 'SYSTEM'}:
            continue
        identificador(dono)
        identificador(tabela)
        identificador(coluna)
        tabela_chave = tabela.lower()
        entrada = esquemas.setdefault(dono, {}).setdefault(tabela_chave, {'tabela': tabela, 'colunas': {}})
        entrada['colunas'][coluna.lower()] = coluna
    compativeis = {dono: tabelas for dono, tabelas in esquemas.items()
        if all(t in tabelas and set(campos) <= set(tabelas[t]['colunas'])
               for t, campos in COLUNAS.items())}
    if not compativeis:
        raise RuntimeError('Não há esquema Oracle com as três tabelas e colunas da C2. '
                           'Nenhum dado foi alterado.')
    comandos = ['prompt C3_INICIO_contagens']
    for dono, tabelas in sorted(compativeis.items()):
        for chave, dados in tabelas.items():
            if chave in COLUNAS:
                comandos.append("SELECT '" + dono + '|' + chave + "|' || COUNT(*) FROM " +
                                identificador(dono) + '.' + identificador(dados['tabela']) + ';')
    comandos.append('prompt C3_FIM_contagens')
    contagens = {dono: {} for dono in compativeis}
    for linha in secao(executar_oracle(comandos, executar), 'contagens'):
        dono, tabela, quantidade = linha.split('|')
        if dono not in contagens or tabela not in COLUNAS or not quantidade.isdigit():
            raise RuntimeError('Contagens Oracle inesperadas; carga cancelada.')
        contagens[dono][tabela] = int(quantidade)
    if any(set(c) != set(COLUNAS) for c in contagens.values()):
        raise RuntimeError('Contagens Oracle incompletas; carga cancelada.')
    preenchidos = [d for d, c in contagens.items() if any(c.values())]
    opcoes = preenchidos or list(compativeis)
    if 'LABDATABASE' in opcoes:
        dono = 'LABDATABASE'
    elif preferido in opcoes:
        dono = preferido
    elif len(opcoes) == 1:
        dono = opcoes[0]
    else:
        raise RuntimeError('Mais de um esquema compatível encontrado: ' + ', '.join(sorted(opcoes)) +
                           '. Seleção automática interrompida para preservar a origem correta.')
    print('Origem Oracle conferida:', dono, contagens[dono])
    if not preenchidos:
        print('Os esquemas compatíveis estão vazios. Não há registros Oracle a migrar.')
    return dono, compativeis[dono]


def ler_oracle(executar=subprocess.run):
    preferido = os.environ.get('ORACLE_USER', ler_env().get('ORACLE_USER', '')).strip("\"'").upper()
    dono, tabelas = descobrir_origem(executar, preferido)
    partes = []
    for tabela, campos in COLUNAS.items():
        valores = []
        for campo in campos:
            coluna = identificador(tabelas[tabela]['colunas'][campo])
            valor = (f"to_char({coluna}, 'YYYY-MM-DD\"T\"HH24:MI:SS')"
                     if campo.startswith('data_') else coluna)
            valores.append(f"'{campo}' VALUE {valor}")
        referencia = identificador(dono) + '.' + identificador(tabelas[tabela]['tabela'])
        ordem = identificador(tabelas[tabela]['colunas'][campos[0]])
        partes += [f'prompt C3_INICIO_{tabela}',
                   'SELECT JSON_OBJECT(' + ', '.join(valores) +
                   f' RETURNING CLOB) FROM {referencia} ORDER BY {ordem};',
                   f'prompt C3_FIM_{tabela}']
    saida = executar_oracle(partes, executar)
    dados = {}
    for tabela, campos in COLUNAS.items():
        registros = [json.loads(linha) for linha in secao(saida, tabela)]
        for doc in registros:
            if set(doc) != set(campos) or any(v is None for v in doc.values()):
                raise ValueError('Registro Oracle incompleto; carga cancelada.')
            for campo in campos:
                if campo.startswith('data_'):
                    doc[campo] = datetime.fromisoformat(doc[campo])
        dados[tabela] = registros
    # Valida referências e unicidade antes de qualquer gravação.
    for tabela, campos in INDICES.items():
        for campo in campos:
            valores = [doc[campo] for doc in dados[tabela]]
            if len(valores) != len(set(valores)):
                raise ValueError('Identificadores duplicados na origem; carga cancelada.')
    fornecedores = {doc['id_fornecedor'] for doc in dados['fornecedores']}
    equipamentos = {doc['id_equipamento'] for doc in dados['equipamentos']}
    if any(d['id_fornecedor'] not in fornecedores for d in dados['equipamentos']) or any(
            d['id_equipamento'] not in equipamentos for d in dados['manutencoes']):
        raise ValueError('Referência ausente na origem; carga cancelada.')
    return dados


def preparar(mongo, leitor=ler_oracle):
    mongo.mongo_client.admin.command('ping')
    contagens = {t: mongo.db[t].count_documents({}) for t in COLUNAS}
    if any(contagens.values()):
        print('MongoDB já possui dados. Carga ignorada; registros existentes preservados.')
        return contagens
    dados = leitor()  # Termina e valida toda a leitura antes de escrever.
    for tabela, campos in INDICES.items():
        for campo in campos:
            mongo.db[tabela].create_index(campo, unique=True)
    # Uma interrupção parcial é preservada; uma nova execução não a sobrescreve.
    for tabela, documentos in dados.items():
        if documentos:
            mongo.db[tabela].insert_many(documentos)
    resultado = {t: mongo.db[t].count_documents({}) for t in COLUNAS}
    print('Dados lidos da origem Oracle conferida e gravados no MongoDB:', resultado)
    if not any(resultado.values()):
        print('A origem conferida está vazia. A aplicação permite iniciar os cadastros.')
    return resultado


def main():
    mongo = MongoQueries()
    mongo.connect()
    try:
        preparar(mongo)
    finally:
        mongo.close()


if __name__ == '__main__':
    try:
        main()
    except Exception as erro:
        # Não imprime configuração, argumentos ou credenciais.
        print('Preparo não concluído:', type(erro).__name__)
        if type(erro) is RuntimeError:
            print(str(erro))
        print('Nenhum usuário, senha ou tabela do Oracle foi alterado.')
        sys.exit(1)
