import unittest
from unittest.mock import MagicMock, patch

import oracledb

from conexion.oracle_queries import OracleQueries


class TestOracleQueries(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict("os.environ", {"ORACLE_USER": "teste", "ORACLE_PASSWORD": "senha-teste", "ORACLE_DSN": "127.0.0.1:1521/XEPDB1"})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_configuracao_por_ambiente(self):
        oracle = OracleQueries()
        self.assertEqual(oracle.user, "teste")
        self.assertEqual(oracle.connectionString(True), "127.0.0.1:1521/XEPDB1")

    def test_close_fecha_cursor_e_conexao_uma_vez(self):
        oracle = OracleQueries()
        conn = MagicMock()
        oracle.conn = conn
        oracle.cur = conn.cursor.return_value
        oracle.close()
        oracle.close()
        conn.cursor.return_value.close.assert_called_once()
        conn.close.assert_called_once()

    def test_erro_na_conexao_nao_deixa_cursor_parcial(self):
        oracle = OracleQueries()
        with patch("conexion.oracle_queries.cx_Oracle.connect", side_effect=oracledb.InterfaceError("conexão fechada")):
            with self.assertRaises(oracledb.InterfaceError):
                oracle.connect()
        self.assertIsNone(oracle.cur)
        oracle.close()

    def test_write_preserva_erro_original_se_rollback_falhar(self):
        oracle = OracleQueries(can_write=True)
        oracle.conn = MagicMock()
        oracle.cur = MagicMock()
        original = oracledb.DatabaseError("falha original")
        oracle.cur.execute.side_effect = original
        oracle.conn.rollback.side_effect = oracledb.InterfaceError("conexão fechada")
        with self.assertRaises(oracledb.DatabaseError) as resultado:
            oracle.write("UPDATE manutencoes SET custo = 0 WHERE id_manutencao = 1")
        self.assertIs(resultado.exception, original)
        oracle.conn.rollback.assert_called_once()

    def test_contexto_fecha_conexao_apos_uso(self):
        with patch("conexion.oracle_queries.cx_Oracle.connect") as conectar:
            with OracleQueries() as oracle:
                self.assertIs(oracle.conn, conectar.return_value)
            conectar.return_value.close.assert_called_once()
