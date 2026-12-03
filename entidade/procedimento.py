from .profissional import Profissional

class Procedimento:

    def __init__(self, descricao: str, custo: float, profissional: Profissional, atendimento=None):
        self.__descricao = descricao
        self.__custo = custo
        self.__profissional = profissional
        self.__atendimento = atendimento

    @property
    def descricao(self):
        return self.__descricao

    @property
    def custo(self):
        return self.__custo

    @property
    def profissional(self):
        return self.__profissional

    @property
    def atendimento(self):
        return self.__atendimento

    @descricao.setter
    def descricao(self, descricao: str):
        self.__descricao = descricao

    @custo.setter
    def custo(self, custo: float):
        self.__custo = custo

    @profissional.setter
    def profissional(self, profissional: Profissional):
        self.__profissional = profissional

    @atendimento.setter
    def atendimento(self, atendimento):
        self.__atendimento = atendimento