from controle.controladorPaciente import ControladorPaciente
from controle.controladorProfissional import ControladorProfissional
from controle.controladorClinica import ControladorClinica
from controle.controladorAtendimento import ControladorAtendimento
from controle.controladorPagamento import ControladorPagamento
from controle.controladorProcedimento import ControladorProcedimento
from controle.controladorRelatorio import ControladorRelatorio
from limite.telaGeral import TelaGeral

class ControladorGeral:
    __instancia = None
    __inicializado = False

    def __new__(cls):
        if cls.__instancia is None:
            cls.__instancia = super().__new__(cls)
        return cls.__instancia

    def __init__(self):
        if self.__inicializado:
            return

        self.__controladorPaciente = ControladorPaciente(self)
        self.__controladorProfissional = ControladorProfissional(self)
        self.__controladorClinica = ControladorClinica(self)
        self.__controladorAtendimento = ControladorAtendimento(self, self.__controladorClinica, self.__controladorPaciente, self.__controladorProfissional)
        self.__controladorPagamento = ControladorPagamento(self)
        self.__controladorProcedimento = ControladorProcedimento(
            self,
            self.__controladorAtendimento,
            self.__controladorProfissional,
        )
        self.__controladorRelatorio = ControladorRelatorio(
            self.__controladorClinica,
            self.__controladorAtendimento,
        )
        self.__telaGeral = TelaGeral()
        self.__inicializado = True
        

    @property
    def controlador_paciente(self):
        return self.__controladorPaciente

    @property
    def controlador_profissional(self):
        return self.__controladorProfissional

    @property
    def controlador_clinica(self):
        return self.__controladorClinica

    @property
    def controlador_atendimento(self):
        return self.__controladorAtendimento

    @property
    def controlador_pagamento(self):
        return self.__controladorPagamento

    @property
    def controlador_procedimento(self):
        return self.__controladorProcedimento

    def inicializa_sistema(self):
        self.abre_tela()

    def cadastra_paciente(self):
        self.__controladorPaciente.abre_tela()

    def cadastra_profissional(self):
        self.__controladorProfissional.abre_tela()

    def cadastra_clinica(self):
        self.__controladorClinica.abre_tela()

    def cadastra_atendimento(self):
        self.__controladorAtendimento.abre_tela()

    def cadastra_pagamento(self):
        self.__controladorPagamento.abre_tela()

    def cadastra_procedimento(self):
        self.__controladorProcedimento.abre_tela()

    def encerra_sistema(self):
        exit(0)

    def abre_tela(self):
        lista_opcoes = {
            1: self.cadastra_paciente,
            2: self.cadastra_profissional,
            3: self.cadastra_clinica,
            4: self.cadastra_atendimento,
            5: self.cadastra_pagamento,
            6: self.__controladorRelatorio.abre_tela,
            7: self.cadastra_procedimento,
            0: self.encerra_sistema
        }

        while True:
            opcao_escolhida = self.__telaGeral.tela_opcoes()

            funcao_escolhida = lista_opcoes.get(opcao_escolhida)

            if funcao_escolhida:
                funcao_escolhida()
            else:
                print("Opção inválida.")