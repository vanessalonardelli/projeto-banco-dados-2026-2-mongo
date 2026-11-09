"""Dublê de equipamento usado exclusivamente nos testes unitários."""


class EquipamentoTeste:
    def __init__(self, id_equipamento):
        self.id_equipamento = id_equipamento

    def get_id_equipamento(self):
        return self.id_equipamento
