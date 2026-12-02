from entidade.clinica import Clinica
from persistencia.DAO import DAO


class ClinicaDAO(DAO):
    def __init__(self):
        super().__init__("clinicas.pkl")

    def add(self, clinica: Clinica):
        if not isinstance(clinica, Clinica):
            raise TypeError("O objeto precisa ser uma Clínica.")
        super().add(clinica.nome, clinica)

    def get(self, key: str):
        if not isinstance(key, str):
            raise TypeError("A chave da clínica precisa ser um nome.")
        return super().get(key)

    def remove(self, key: str):
        if not isinstance(key, str):
            raise TypeError("A chave da clínica precisa ser um nome.")
        return super().remove(key)
