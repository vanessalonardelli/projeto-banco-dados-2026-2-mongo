from model.fornecedores import Fornecedor


class Equipamento:
    def __init__(self,
                 id_equipamento: int = None,
                 fornecedor: Fornecedor = None,
                 nome: str = None,
                 modelo: str = None,
                 numero_serie: str = None,
                 data_aquisicao: str = None
                 ):
        self.set_id_equipamento(id_equipamento)
        self.set_fornecedor(fornecedor)
        self.set_nome(nome)
        self.set_modelo(modelo)
        self.set_numero_serie(numero_serie)
        self.set_data_aquisicao(data_aquisicao)

    def set_id_equipamento(self, id_equipamento: int):
        self.id_equipamento = id_equipamento

    def set_fornecedor(self, fornecedor: Fornecedor):
        self.fornecedor = fornecedor

    def set_nome(self, nome: str):
        self.nome = nome

    def set_modelo(self, modelo: str):
        self.modelo = modelo

    def set_numero_serie(self, numero_serie: str):
        self.numero_serie = numero_serie

    def set_data_aquisicao(self, data_aquisicao: str):
        self.data_aquisicao = data_aquisicao

    def get_id_equipamento(self) -> int:
        return self.id_equipamento

    def get_fornecedor(self) -> Fornecedor:
        return self.fornecedor

    def get_nome(self) -> str:
        return self.nome

    def get_modelo(self) -> str:
        return self.modelo

    def get_numero_serie(self) -> str:
        return self.numero_serie

    def get_data_aquisicao(self) -> str:
        return self.data_aquisicao

    def to_string(self) -> str:
        nome_fornecedor = (
            self.get_fornecedor().get_nome()
            if self.get_fornecedor() is not None
            else "Não informado"
        )

        return (
            f"ID: {self.get_id_equipamento()} | "
            f"Fornecedor: {nome_fornecedor} | "
            f"Nome: {self.get_nome()} | "
            f"Modelo: {self.get_modelo()} | "
            f"Número de série: {self.get_numero_serie()} | "
            f"Data de aquisição: {self.get_data_aquisicao()}"
        )
