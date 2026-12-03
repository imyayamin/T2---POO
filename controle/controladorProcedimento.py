from entidade.procedimento import Procedimento
from limite.telaProcedimento import TelaProcedimento
from persistencia.procedimentoDAO import ProcedimentoDAO


class ControladorProcedimento:

    def __init__(self, controladorGeral, controladorAtendimento, controladorProfissional):
        self.__controladorGeral = controladorGeral
        self.__controladorAtendimento = controladorAtendimento
        self.__controladorProfissional = controladorProfissional
        self.__procedimentoDAO = ProcedimentoDAO()
        self.__telaProcedimento = TelaProcedimento()
        self.__sincronizar_procedimentos()

    def __sincronizar_procedimentos(self):
        procedimentos_antigos = []
        for atendimento in self.__controladorAtendimento.atendimentos:
            for procedimento in atendimento.procedimentos:
                procedimento.atendimento = atendimento
                procedimentos_antigos.append(procedimento)

        if not self.__procedimentoDAO.get_all():
            for procedimento in procedimentos_antigos:
                self.__procedimentoDAO.add(procedimento)

        for atendimento in self.__controladorAtendimento.atendimentos:
            atendimento.procedimentos.clear()

        for procedimento in self.__procedimentoDAO.get_all():
            if procedimento.atendimento is None:
                raise ValueError("Um procedimento não está ligado a um atendimento.")

            atendimento = self.__controladorAtendimento.localizar_atendimento(
                procedimento.atendimento
            )
            if atendimento is None:
                raise ValueError(
                    "Não foi possível localizar o atendimento do procedimento."
                )

            procedimento.atendimento = atendimento
            profissional = self.__controladorProfissional.pega_profissional_por_cpf(
                procedimento.profissional.cpf
            )
            if profissional is not None:
                procedimento.profissional = profissional
            atendimento.procedimentos.append(procedimento)

        self.atualizar_procedimentos()
        self.__controladorAtendimento.atualizar_atendimentos()

    @property
    def procedimentos(self):
        return self.__procedimentoDAO.get_all()

    def atualizar_procedimentos(self):
        for procedimento in self.procedimentos:
            self.__procedimentoDAO.remove(procedimento)
            self.__procedimentoDAO.add(procedimento)

    def remover_do_atendimento(self, atendimento):
        for procedimento in self.procedimentos:
            if procedimento.atendimento is atendimento:
                atendimento.procedimentos.remove(procedimento)
                self.__procedimentoDAO.remove(procedimento)

    def abre_tela(self):
        atendimento = self.__telaProcedimento.escolher_atendimento(
            self.__controladorAtendimento.atendimentos
        )
        if atendimento is None:
            return

        profissional = self.__telaProcedimento.escolher_profissional(
            self.__controladorProfissional.profissionais
        )
        if profissional is None:
            return

        descricao = self.__telaProcedimento.informar_descricao()
        if descricao is None:
            return

        custo = self.__telaProcedimento.informar_custo()
        if custo is None:
            return

        mensagem = self.registrar_procedimento(atendimento, descricao, custo, profissional)

        self.__telaProcedimento.mostra_mensagem(mensagem)

    def registrar_procedimento(self, atendimento, descricao, custo, profissional):
        if atendimento not in self.__controladorAtendimento.atendimentos:
            return "Atendimento não encontrado."

        if profissional not in self.__controladorProfissional.profissionais:
            return "Profissional não encontrado."

        if not descricao.strip():
            return "A descrição do procedimento não pode ser vazia."

        if custo <= 0:
            return "O custo do procedimento deve ser maior que zero."

        procedimento = Procedimento(descricao, custo, profissional, atendimento)

        atendimento.adicionar_procedimento(procedimento)
        self.__procedimentoDAO.add(procedimento)
        self.__controladorAtendimento.atualizar_atendimentos()

        return "Procedimento cadastrado com sucesso!"