"""Cria três tabelas e três sequências do SQL original em schema de testes vazio."""

import re

from tests.oracle_ambiente import RAIZ, obter_conexao_teste


def preparar():
    original = (RAIZ / "sql/create_tables_manutencao.sql").read_text()
    comandos = re.findall(r"CREATE\s+(?:SEQUENCE|TABLE)\s+.*?;", original,
                          flags=re.IGNORECASE | re.DOTALL)
    if len(comandos) != 6:
        raise RuntimeError("O SQL original mudou; revise o preparo dos testes.")
    with obter_conexao_teste() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM user_objects")
            if cursor.fetchone()[0] != 0:
                raise RuntimeError("O schema não está vazio. Nenhum objeto será alterado ou removido.")
            for comando in comandos:
                cursor.execute(comando.rstrip().removesuffix(";"))
        print(f"Oracle {conexao.version}: criadas 3 tabelas e 3 sequências no schema vazio de testes.")
        print("Nenhum DROP ou INSERT do script original foi executado.")


if __name__ == "__main__":
    preparar()
