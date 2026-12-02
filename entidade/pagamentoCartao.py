from .abstractPagamento import Pagamento

class PagamentoCartao(Pagamento):

    def __init__(self, data_pagamento, atendimento, paciente, valor_pago, numero_cartao, bandeira, parcela):
        super().__init__(data_pagamento, atendimento, paciente, valor_pago)

        try:
            int(numero_cartao)
        except ValueError:
            self.__numero_cartao_valido = False
        else:
            self.__numero_cartao_valido = len(numero_cartao) == 16
        self.__ultimos_digitos_cartao = (
            numero_cartao[-4:] if self.__numero_cartao_valido else ""
        )
        self.__bandeira = bandeira.strip().lower()
        self.__parcela = parcela

    @property
    def ultimos_digitos_cartao(self):
        return self.__ultimos_digitos_cartao

    @property
    def bandeira(self):
        return self.__bandeira

    @property
    def parcela(self):
        return self.__parcela

    @bandeira.setter
    def bandeira(self, bandeira: str):
        self.__bandeira = bandeira

    @parcela.setter
    def parcela(self, parcela: int):
        self.__parcela = parcela

    def processar_pagamento(self):

        if not self.__numero_cartao_valido:
            return False

        if self.__bandeira not in ["visa", "mastercard", "elo"]:
            return False

        if self.__parcela < 1 or self.__parcela > 3:
            return False

        return True