from entidade.procedimento import Procedimento
from persistencia.DAO import DAO


class ProcedimentoDAO(DAO):
    def __init__(self):
        super().__init__("procedimentos.pkl")

    def add(self, procedimento: Procedimento):
        if not isinstance(procedimento, Procedimento):
            raise TypeError("O objeto precisa ser um Procedimento.")
        chave = self._proxima_chave_inteira()
        super().add(chave, procedimento)

    def get(self, key: int):
        if not isinstance(key, int):
            raise TypeError("A chave do procedimento precisa ser inteira.")
        return super().get(key)

    def remove(self, procedimento):
        if isinstance(procedimento, Procedimento):
            return self._remove_por_identidade(procedimento)
        if not isinstance(procedimento, int):
            raise TypeError("Informe um procedimento ou uma chave inteira.")
        return super().remove(procedimento)
