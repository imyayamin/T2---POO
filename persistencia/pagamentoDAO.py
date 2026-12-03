from entidade.abstractPagamento import Pagamento
from persistencia.DAO import DAO


class PagamentoDAO(DAO):
    def __init__(self):
        super().__init__("pagamentos.pkl")

    def add(self, pagamento: Pagamento):
        if not isinstance(pagamento, Pagamento):
            raise TypeError("O objeto precisa ser um Pagamento.")
        chave = self._proxima_chave_inteira()
        super().add(chave, pagamento)

    def get(self, key: int):
        if not isinstance(key, int):
            raise TypeError("A chave do pagamento precisa ser inteira.")
        return super().get(key)

    def remove(self, pagamento):
        if isinstance(pagamento, Pagamento):
            return self._remove_por_identidade(pagamento)
        if not isinstance(pagamento, int):
            raise TypeError("Informe um pagamento ou uma chave inteira.")
        return super().remove(pagamento)
