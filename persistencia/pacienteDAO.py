from entidade.paciente import Paciente
from persistencia.DAO import DAO

class PacienteDAO(DAO):
    def __init__(self):
        super().__init__('pacientes.pkl')

    def add(self, paciente: Paciente):
        if not isinstance(paciente, Paciente):
            raise TypeError("O objeto precisa ser um Paciente.")
        self.__validar_cpf(paciente.cpf)
        self.__validar_celular(paciente.celular)
        super().add(paciente.cpf, paciente)

    def get(self, key: str):
        self.__validar_cpf(key)
        return super().get(key)

    def remove(self, key: str):
        self.__validar_cpf(key)
        return super().remove(key)

    def __validar_cpf(self, cpf):
        if not isinstance(cpf, str):
            raise TypeError("O CPF do paciente precisa ser texto.")
        if len(cpf) != 11:
            raise ValueError("O CPF do paciente precisa ter 11 dígitos.")
        for caractere in cpf:
            if caractere not in "0123456789":
                raise ValueError("O CPF do paciente precisa ter 11 dígitos.")

    def __validar_celular(self, celular):
        if not isinstance(celular, str):
            raise TypeError("O celular do paciente precisa ser texto.")
        if len(celular) != 11 or any(
            caractere not in "0123456789" for caractere in celular
        ):
            raise ValueError("O celular do paciente precisa ter 11 dígitos.")