from entidade.profissional import Profissional
from persistencia.DAO import DAO

class ProfissionalDAO(DAO):
    def __init__(self):
        super().__init__("profissionais.pkl")

    def add(self, profissional: Profissional):
        if not isinstance(profissional, Profissional):
            raise TypeError("O objeto precisa ser um Profissional.")
        self.__validar_cpf(profissional.cpf)
        self.__validar_celular(profissional.celular)
        super().add(profissional.cpf, profissional)

    def get(self, key: str):
        self.__validar_cpf(key)
        return super().get(key)

    def remove(self, key: str):
        self.__validar_cpf(key)
        return super().remove(key)

    def __validar_cpf(self, cpf):
        if not isinstance(cpf, str):
            raise TypeError("O CPF do profissional precisa ser texto.")
        if len(cpf) != 11:
            raise ValueError("O CPF do profissional precisa ter 11 dígitos.")
        try:
            int(cpf)
        except ValueError:
            raise ValueError("O CPF do profissional precisa ter 11 dígitos.")

    def __validar_celular(self, celular):
        if not isinstance(celular, str):
            raise TypeError("O celular do profissional precisa ser texto.")
        if len(celular) != 11 or any(
            caractere not in "0123456789" for caractere in celular
        ):
            raise ValueError("O celular do profissional precisa ter 11 dígitos.")
