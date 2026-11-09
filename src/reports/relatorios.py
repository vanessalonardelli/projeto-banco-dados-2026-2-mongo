from pathlib import Path

from conexion.oracle_queries import OracleQueries


class Relatorio:
    def __init__(self):
        pasta_sql = Path(__file__).resolve().parents[1] / "sql"
        self.query_relatorio_custo_por_equipamento = (
            pasta_sql / "relatorio_custo_por_equipamento.sql"
        ).read_text().strip().removesuffix(";")
        self.query_relatorio_manutencoes = (
            pasta_sql / "relatorio_manutencoes.sql"
        ).read_text().strip().removesuffix(";")

    def _exibir(self, query, titulo):
        with OracleQueries() as oracle:
            dados = oracle.sqlToDataFrame(query)
        print(titulo)
        print(dados.to_string(index=False) if not dados.empty else "Nenhum registro para exibir.")
        input("Pressione Enter para voltar aos relatórios.")
        return dados

    def get_relatorio_custo_por_equipamento(self):
        return self._exibir(self.query_relatorio_custo_por_equipamento,
                            "Custo Total de Manutenções por Equipamento")

    def get_relatorio_manutencoes(self):
        return self._exibir(self.query_relatorio_manutencoes,
                            "Manutenções com Equipamento e Fornecedor")
