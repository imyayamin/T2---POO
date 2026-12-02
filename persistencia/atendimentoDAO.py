from entidade.atendimento import Atendimento
from persistencia.DAO import DAO


class AtendimentoDAO(DAO):
    def __init__(self):
        super().__init__("atendimentos.pkl")

    def add(self, atendimento: Atendimento):
        if not isinstance(atendimento, Atendimento):
            raise TypeError("O objeto precisa ser um Atendimento.")
        chave = self._proxima_chave_inteira()
        super().add(chave, atendimento)

    def get(self, key: int):
        if not isinstance(key, int):
            raise TypeError("A chave do atendimento precisa ser inteira.")
        return super().get(key)

    def remove(self, atendimento):
        if isinstance(atendimento, Atendimento):
            return self._remove_por_identidade(atendimento)
        if not isinstance(atendimento, int):
            raise TypeError("Informe um atendimento ou uma chave inteira.")
        return super().remove(atendimento)