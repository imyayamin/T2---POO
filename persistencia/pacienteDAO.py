from entidade.paciente import Paciente
from persistencia.DAO import DAO

class PacienteDAO(DAO):
    def __init__(self):
        super().__init__('pacientes.pkl')

    def add(self, paciente: Paciente):
        if (isinstance(paciente.CPF, int)) and (paciente is not None) and isinstance(paciente, Paciente):
            super().add(paciente.CPF, paciente)

    def get(self, key: int):   
        if isinstance(key, int):
            return super().get(key)

    def remove(self, key: int):
        if isinstance(key, int):
            return super().remove(key)