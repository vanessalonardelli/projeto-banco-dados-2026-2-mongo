"""Conexão restrita ao schema local exclusivo dos testes; não é a conexão do app."""

import os
import re
from pathlib import Path

import oracledb

RAIZ = Path(__file__).resolve().parents[1]


def obter_conexao_teste():
    if os.environ.get("FAESA_ORACLE_TESTS") != "1":
        raise RuntimeError("Os testes Oracle exigem FAESA_ORACLE_TESTS=1.")
    arquivo = RAIZ / ".env.oracle-test"
    config = {}
    if arquivo.is_file():
        for linha in arquivo.read_text().splitlines():
            if linha.strip() and not linha.lstrip().startswith("#"):
                chave, valor = linha.split("=", 1)
                config[chave] = valor
    for chave in ("ORACLE_TEST_USER", "ORACLE_TEST_PASSWORD", "ORACLE_TEST_DSN"):
        if chave in os.environ:
            config[chave] = os.environ[chave]
    if config.get("ORACLE_TEST_USER") != "LUCAS_C2_TEST":
        raise RuntimeError("Use exclusivamente o usuário LUCAS_C2_TEST.")
    if not re.fullmatch(r"127\.0\.0\.1:\d+/XEPDB1", config.get("ORACLE_TEST_DSN", "")):
        raise RuntimeError("O Oracle de testes deve usar 127.0.0.1 e serviço XEPDB1.")
    if not config.get("ORACLE_TEST_PASSWORD"):
        raise RuntimeError("Configure a senha local do schema de testes.")
    conexao = oracledb.connect(user=config["ORACLE_TEST_USER"],
                              password=config["ORACLE_TEST_PASSWORD"],
                              dsn=config["ORACLE_TEST_DSN"])
    with conexao.cursor() as cursor:
        cursor.execute("SELECT SYS_CONTEXT('USERENV', 'SESSION_USER'), "
                       "SYS_CONTEXT('USERENV', 'CON_NAME') FROM dual")
        usuario, servico = cursor.fetchone()
    if usuario != "LUCAS_C2_TEST" or servico != "XEPDB1" or not conexao.version.startswith("21."):
        conexao.close()
        raise RuntimeError("A conexão não corresponde ao schema Oracle 21c XE de testes.")
    return conexao
