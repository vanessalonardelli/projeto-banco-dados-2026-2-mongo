"""Modelo de manutenção conforme sql/create_tables_manutencao.sql."""

from datetime import date
from decimal import Decimal, DecimalException
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from model.equipamentos import Equipamento


class Manutencao:
    def __init__(self, equipamento: "Equipamento", data_manutencao: date,
                 tipo_manutencao: str, status: str, descricao: str,
                 custo: Decimal, id_manutencao: int | None = None):
        self.set_id_manutencao(id_manutencao)
        self.set_equipamento(equipamento)
        self.set_data_manutencao(data_manutencao)
        self.set_tipo_manutencao(tipo_manutencao)
        self.set_status(status)
        self.set_descricao(descricao)
        self.set_custo(custo)

    @staticmethod
    def validar_id(valor, nome="ID", permitir_none=False):
        if valor is None and permitir_none:
            return
        if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
            raise ValueError(f"{nome} deve ser um inteiro positivo.")

    @staticmethod
    def _validar_texto(valor, nome, limite):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"{nome} é obrigatório.")
        valor = valor.strip()
        if len(valor) > limite:
            raise ValueError(f"{nome} deve ter no máximo {limite} caracteres.")
        return valor

    def get_id_manutencao(self):
        return self.__id_manutencao

    def set_id_manutencao(self, valor):
        self.validar_id(valor, "ID da manutenção", permitir_none=True)
        self.__id_manutencao = valor

    def get_equipamento(self) -> "Equipamento":
        return self.__equipamento

    def set_equipamento(self, equipamento: "Equipamento"):
        if not callable(getattr(equipamento, "get_id_equipamento", None)):
            raise ValueError("Informe um objeto Equipamento com get_id_equipamento().")
        self.validar_id(equipamento.get_id_equipamento(), "ID do equipamento",
                        permitir_none=True)
        self.__equipamento = equipamento

    def get_id_equipamento(self):
        """A FK vem da associação; para trocá-la, use set_equipamento()."""
        return self.__equipamento.get_id_equipamento()

    def get_data_manutencao(self):
        return self.__data_manutencao

    def set_data_manutencao(self, valor):
        if type(valor) is not date:
            raise ValueError("Data da manutenção deve ser datetime.date.")
        self.__data_manutencao = valor

    def get_tipo_manutencao(self):
        return self.__tipo_manutencao

    def set_tipo_manutencao(self, valor):
        self.__tipo_manutencao = self._validar_texto(valor, "Tipo de manutenção", 20)

    def get_status(self):
        return self.__status

    def set_status(self, valor):
        self.__status = self._validar_texto(valor, "Status", 20)

    def get_descricao(self):
        return self.__descricao

    def set_descricao(self, valor):
        self.__descricao = self._validar_texto(valor, "Descrição", 255)

    def get_custo(self):
        return self.__custo

    def set_custo(self, valor):
        try:
            custo = Decimal(str(valor))
            if not custo.is_finite() or custo.copy_abs() > Decimal("9999999.99"):
                raise ValueError("Custo deve caber em NUMBER(9,2).")
            centavos = custo.quantize(Decimal("0.01"))
            if custo != centavos:
                raise ValueError("Custo deve ter no máximo duas casas decimais.")
        except (DecimalException, TypeError, ValueError) as erro:
            raise ValueError("Custo deve ser um número decimal válido.") from erro
        # O SQL permite valores negativos; uma regra adicional depende do grupo.
        self.__custo = centavos

    def to_string(self):
        return (
            f"Manutenção: {self.get_id_manutencao()} | "
            f"Equipamento: {self.get_id_equipamento()} | "
            f"Data: {self.get_data_manutencao().strftime('%d/%m/%Y')} | "
            f"Tipo: {self.get_tipo_manutencao()} | Status: {self.get_status()} | "
            f"Descrição: {self.get_descricao()} | Custo: {self.get_custo():.2f}"
        )
