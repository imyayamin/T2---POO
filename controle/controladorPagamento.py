from entidade.pagamentoCartao import PagamentoCartao
from entidade.pagamentoDinheiro import PagamentoDinheiro
from entidade.pagamentoPix import PagamentoPix
from limite.telaPagamento import TelaPagamento
from persistencia.pagamentoDAO import PagamentoDAO

class ControladorPagamento:
    def __init__(self, controladorGeral):
        self.__controladorGeral = controladorGeral
        self.__controladorAtendimento = controladorGeral.controlador_atendimento
        self.__pagamentoDAO = PagamentoDAO()
        self.__tela_pagamento = TelaPagamento()
        self.__sincronizar_pagamentos()

    def __sincronizar_pagamentos(self):
        pagamentos_antigos = []
        for atendimento in self.__controladorAtendimento.atendimentos:
            for pagamento in atendimento.pagamentos:
                pagamento.atendimento = atendimento
                pagamento.paciente = atendimento.paciente
                pagamentos_antigos.append(pagamento)

        if not self.__pagamentoDAO.get_all():
            for pagamento in pagamentos_antigos:
                self.__pagamentoDAO.add(pagamento)

        for atendimento in self.__controladorAtendimento.atendimentos:
            atendimento.pagamentos.clear()

        for pagamento in self.__pagamentoDAO.get_all():
            if pagamento.atendimento is None:
                raise ValueError("Um pagamento não está ligado a um atendimento.")

            atendimento = self.__controladorAtendimento.localizar_atendimento(
                pagamento.atendimento
            )
            if atendimento is None:
                raise ValueError("Não foi possível localizar o atendimento do pagamento.")

            pagamento.atendimento = atendimento
            pagamento.paciente = atendimento.paciente
            atendimento.pagamentos.append(pagamento)

        self.atualizar_pagamentos()
        self.__controladorAtendimento.atualizar_atendimentos()

    @property
    def pagamentos(self):
        return self.__pagamentoDAO.get_all()

    def atualizar_pagamentos(self):
        for pagamento in self.pagamentos:
            self.__pagamentoDAO.remove(pagamento)
            self.__pagamentoDAO.add(pagamento)

    def remover_do_atendimento(self, atendimento):
        for pagamento in self.pagamentos:
            if pagamento.atendimento is atendimento:
                atendimento.remover_pagamento(pagamento)
                self.__pagamentoDAO.remove(pagamento)

    def abre_tela(self):
        opcoes = {
            1: self.cadastrar_pagamento,
            2: self.listar_pagamentos,
            3: self.editar_pagamento,
            4: self.remover_pagamento,
        }

        while True:
            opcao = self.__tela_pagamento.tela_opcoes()
            if opcao == 0:
                return

            funcao = opcoes.get(opcao)
            if funcao is None:
                self.__tela_pagamento.mostrar_mensagem("Opção inválida.")
                continue
            funcao()

    def realizar_pagamento(self, tipo, data_pagamento, atendimento, paciente, valor_pago=None, cpf_pagador=None, numero_cartao=None, bandeira=None, parcelas=None):

        if atendimento not in self.__controladorGeral.controlador_atendimento.atendimentos:
            return "Atendimento não cadastrado."

        if atendimento.calcular_valor_restante() <= 0:
            return "O atendimento já foi totalmente pago."

        match tipo:

            case "1":
                return self.__realizar_pagamento_dinheiro(data_pagamento, atendimento, paciente, valor_pago)

            case "2":
                return self.__realizar_pagamento_pix(data_pagamento, atendimento, paciente, valor_pago, cpf_pagador)

            case "3":
                return self.__realizar_pagamento_cartao(
                    data_pagamento,
                    atendimento,
                    paciente,
                    valor_pago,
                    numero_cartao,
                    bandeira,
                    parcelas,
                )

            case _:
                return "Opção inválida."

    def __realizar_pagamento_dinheiro(self, data_pagamento, atendimento, paciente, valor_pago):

        pagamento = PagamentoDinheiro(data_pagamento, atendimento, paciente, valor_pago)

        return self.__registrar_pagamento(atendimento, pagamento)

    def __realizar_pagamento_pix(self, data_pagamento, atendimento, paciente, valor_pago, cpf_pagador):

        pagamento = PagamentoPix(data_pagamento, atendimento, paciente, valor_pago, cpf_pagador)

        return self.__registrar_pagamento(atendimento, pagamento)

    def __realizar_pagamento_cartao(
        self,
        data_pagamento,
        atendimento,
        paciente,
        valor_pago,
        numero_cartao,
        bandeira,
        parcelas,
    ):
        pagamento = PagamentoCartao(
            data_pagamento,
            atendimento,
            paciente,
            valor_pago,
            numero_cartao,
            bandeira,
            parcelas,
        )

        return self.__registrar_pagamento(atendimento, pagamento)

    def __registrar_pagamento(self, atendimento, pagamento):
        resultado = atendimento.registrar_pagamento(pagamento)
        if pagamento in atendimento.pagamentos:
            self.__pagamentoDAO.add(pagamento)
            self.__controladorAtendimento.atualizar_atendimentos()
        return resultado

    def cadastrar_pagamento(self):
        dados = self.__tela_pagamento.pega_dados_pagamento(
            self.__controladorGeral.controlador_atendimento.atendimentos
        )
        if dados is None:
            return

        mensagem = self.realizar_pagamento(**dados)
        self.__tela_pagamento.mostrar_mensagem(mensagem)

    def listar_pagamentos(self):
        registros = self.__registros_pagamento()
        self.__tela_pagamento.lista_pagamentos(registros)
        return self.pagamentos

    def editar_pagamento(self):
        registros = self.__registros_pagamento()
        if not registros:
            self.__tela_pagamento.mostrar_mensagem(
                "Nenhum pagamento cadastrado."
            )
            return

        registro = self.__tela_pagamento.seleciona_pagamento(registros)
        if registro is None:
            return

        pagamento_original, atendimento_original = registro
        dados = self.__tela_pagamento.pega_dados_pagamento(
            self.__controladorGeral.controlador_atendimento.atendimentos
        )
        if dados is None:
            return

        if not atendimento_original.remover_pagamento(pagamento_original):
            self.__tela_pagamento.mostrar_mensagem(
                "Não foi possível alterar o pagamento."
            )
            return
        self.__pagamentoDAO.remove(pagamento_original)
        self.__controladorAtendimento.atualizar_atendimentos()

        pagamentos_antes = len(dados["atendimento"].pagamentos)
        mensagem = self.realizar_pagamento(**dados)
        novo_pagamento_criado = (
            len(dados["atendimento"].pagamentos) > pagamentos_antes
        )
        if not novo_pagamento_criado:
            resultado_restauracao = atendimento_original.registrar_pagamento(
                pagamento_original
            )
            if pagamento_original not in atendimento_original.pagamentos:
                self.__tela_pagamento.mostrar_mensagem(
                    "Falha ao restaurar o pagamento original: "
                    f"{resultado_restauracao}"
                )
            else:
                self.__pagamentoDAO.add(pagamento_original)
                self.__controladorAtendimento.atualizar_atendimentos()
            self.__tela_pagamento.mostrar_mensagem(mensagem)
            return

        self.__tela_pagamento.mostrar_mensagem(
            "Pagamento atualizado com sucesso."
        )

    def remover_pagamento(self):
        registros = self.__registros_pagamento()
        if not registros:
            self.__tela_pagamento.mostrar_mensagem(
                "Nenhum pagamento cadastrado."
            )
            return

        registro = self.__tela_pagamento.seleciona_pagamento(registros)
        if registro is None:
            return

        pagamento, atendimento = registro
        if not self.__tela_pagamento.confirmar_remocao():
            self.__tela_pagamento.mostrar_mensagem("Remoção cancelada.")
            return

        if atendimento.remover_pagamento(pagamento):
            self.__pagamentoDAO.remove(pagamento)
            self.__controladorAtendimento.atualizar_atendimentos()
            self.__tela_pagamento.mostrar_mensagem(
                "Pagamento removido com sucesso."
            )
        else:
            self.__tela_pagamento.mostrar_mensagem(
                "Não foi possível remover o pagamento."
            )

    def __registros_pagamento(self):
        registros = []
        for pagamento in self.pagamentos:
            registros.append((pagamento, pagamento.atendimento))
        return registros