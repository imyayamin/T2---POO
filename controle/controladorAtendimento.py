from entidade.atendimento import Atendimento
from exceptions.exceptions import (EntradaInvalidaException, HorarioInvalidoException)
from limite.telaAtendimento import TelaAtendimento
from persistencia.atendimentoDAO import AtendimentoDAO

class ControladorAtendimento:
    def __init__(self, controladorGeral, ControladorClinica, ControladorPaciente, ControladorProfissional):
        self.__controladorGeral = controladorGeral
        self.__controladorClinica = ControladorClinica
        self.__controladorPaciente = ControladorPaciente
        self.__controladorProfissional = ControladorProfissional
        self.__repositorio = AtendimentoDAO()
        self.__reconciliar_referencias()
        self.__tela_atendimento = TelaAtendimento(
            self, 
            self.__controladorClinica, 
            self.__controladorPaciente, 
            self.__controladorProfissional
        )

    @property
    def atendimentos(self):
        return self.__repositorio.get_all()

    def atualizar_atendimentos(self):
        for atendimento in self.atendimentos:
            self.__repositorio.remove(atendimento)
            self.__repositorio.add(atendimento)

    def localizar_atendimento(self, referencia):
        for atendimento in self.atendimentos:
            if atendimento.data == referencia.data:
                if atendimento.horario_inicio == referencia.horario_inicio:
                    if atendimento.horario_fim == referencia.horario_fim:
                        if atendimento.clinica.nome == referencia.clinica.nome:
                            if atendimento.paciente.cpf == referencia.paciente.cpf:
                                if atendimento.profissional.cpf == referencia.profissional.cpf:
                                    return atendimento
        return None

    def __reconciliar_referencias(self):
        clinicas = {
            clinica.nome: clinica
            for clinica in self.__controladorClinica.clinicas
        }
        pacientes = {
            paciente.cpf: paciente
            for paciente in self.__controladorPaciente.pacientes
        }
        profissionais = {
            profissional.cpf: profissional
            for profissional in self.__controladorProfissional.profissionais
        }

        for atendimento in self.atendimentos:
            clinica = clinicas.get(atendimento.clinica.nome)
            if clinica is not None:
                atendimento.clinica = clinica

            paciente = pacientes.get(atendimento.paciente.cpf)
            if paciente is not None:
                atendimento.paciente = paciente

            profissional = profissionais.get(atendimento.profissional.cpf)
            if profissional is not None:
                atendimento.profissional = profissional

            for procedimento in atendimento.procedimentos:
                procedimento.atendimento = atendimento
                profissional = profissionais.get(procedimento.profissional.cpf)
                if profissional is not None:
                    procedimento.profissional = profissional

            for pagamento in atendimento.pagamentos:
                pagamento.atendimento = atendimento
                pagamento.paciente = atendimento.paciente

        self.atualizar_atendimentos()

    def abre_tela(self):
        lista_opcoes = {
            1: self.cadastrar_atendimento,
            2: self.listar_atendimentos,
            3: self.editar_atendimento,
            4: self.remover_atendimento,
        }

        while True:
            opcao = self.__tela_atendimento.tela_opcoes()
            if opcao == 0:
                return

            funcao_escolhida = lista_opcoes.get(opcao)
            try:
                if funcao_escolhida is None:
                    raise ValueError("Opção inválida.")
                funcao_escolhida()
            except EntradaInvalidaException as e:
                self.__tela_atendimento.mostra_mensagem(str(e))
            except ValueError as e:
                self.__tela_atendimento.mostra_mensagem(str(e))

    def horario_dentro_da_clinica(self, clinica, horario_inicio, horario_fim):
        horario_abertura = clinica.horario_funcionamento_inicial
        horario_fechamento = clinica.horario_funcionamento_final
        horarios_validos = (
            isinstance(horario_abertura, int)
            and not isinstance(horario_abertura, bool)
            and isinstance(horario_fechamento, int)
            and not isinstance(horario_fechamento, bool)
            and 0 <= horario_abertura < 24
            and 1 <= horario_fechamento <= 24
            and horario_abertura < horario_fechamento
        )
        if not horarios_validos:
            return False

        inicio = horario_inicio.hour * 60 + horario_inicio.minute
        fim = horario_fim.hour * 60 + horario_fim.minute

        if inicio < horario_abertura * 60:
            return False
        if fim > horario_fechamento * 60:
            return False
        return True
    
    def agendar_atendimento(
        self, clinica, paciente, profissional, data,
        horario_inicio, horario_fim, tipo_atendimento
    ):
        mensagem_validacao = self.validar_atendimento(
            clinica,
            paciente,
            profissional,
            data,
            horario_inicio,
            horario_fim,
            tipo_atendimento,
        )
        if mensagem_validacao is not None:
            return mensagem_validacao

        valor = self.obter_valor_atendimento(tipo_atendimento)
        novo = Atendimento(
            clinica,
            paciente,
            profissional,
            data,
            horario_inicio,
            horario_fim,
            tipo_atendimento,
            valor,
        )
        self.__repositorio.add(novo)
        return "Atendimento agendado com sucesso!"

    def validar_atendimento(
        self, clinica, paciente, profissional, data,
        horario_inicio, horario_fim, tipo_atendimento,
        atendimento_ignorado=None,
    ):
        if clinica not in self.__controladorClinica.clinicas:
            return "Clínica não cadastrada!"
        if paciente not in self.__controladorPaciente.pacientes:
            return "Paciente não cadastrado!"
        if profissional not in self.__controladorProfissional.profissionais:
            return "Profissional não cadastrado!"

        if horario_fim <= horario_inicio:
            return "O horário final deve ser maior que o inicial!"

        if not self.horario_dentro_da_clinica(clinica, horario_inicio, horario_fim):
            return (
                "Fora do horário da clínica "
                f"({clinica.horario_funcionamento_inicial}h às "
                f"{clinica.horario_funcionamento_final}h)!"
            )

        for atendimento in self.atendimentos:
            if atendimento is atendimento_ignorado:
                continue

            if atendimento.data == data:
                if atendimento.profissional == profissional:
                    if horario_inicio < atendimento.horario_fim:
                        if horario_fim > atendimento.horario_inicio:
                            return "Horário não disponível!"

        if self.obter_valor_atendimento(tipo_atendimento) is None:
            return "Tipo de atendimento inválido!"

        return None

    def cadastrar_atendimento(self):
        try:
            dados = self.__tela_atendimento.pega_dados_atendimento()
        except (
            EntradaInvalidaException,
            HorarioInvalidoException,
            ValueError,
        ) as e:
            self.__tela_atendimento.mostra_mensagem(str(e))
            return
        if dados is None:
            return

        resultado = self.agendar_atendimento(**dados)
        self.__tela_atendimento.mostra_mensagem(resultado)

    def listar_atendimentos(self):
        atendimentos = self.atendimentos
        self.__tela_atendimento.lista_atendimentos(atendimentos)
        return atendimentos

    def editar_atendimento(self):
        atendimentos = self.atendimentos
        if not atendimentos:
            self.__tela_atendimento.mostra_mensagem(
                "Nenhum atendimento cadastrado."
            )
            return

        atendimento = self.__tela_atendimento.seleciona_atendimento(
            atendimentos
        )
        if atendimento is None:
            return

        try:
            dados = self.__tela_atendimento.pega_dados_atendimento()
        except (
            EntradaInvalidaException,
            HorarioInvalidoException,
            ValueError,
        ) as e:
            self.__tela_atendimento.mostra_mensagem(str(e))
            return
        if dados is None:
            return

        mensagem_validacao = self.validar_atendimento(
            **dados,
            atendimento_ignorado=atendimento,
        )
        if mensagem_validacao is not None:
            self.__tela_atendimento.mostra_mensagem(mensagem_validacao)
            return

        atendimento.clinica = dados["clinica"]
        atendimento.paciente = dados["paciente"]
        for pagamento in atendimento.pagamentos:
            pagamento.paciente = atendimento.paciente
        atendimento.profissional = dados["profissional"]
        atendimento.data = dados["data"]
        atendimento.horario_inicio = dados["horario_inicio"]
        atendimento.horario_fim = dados["horario_fim"]
        atendimento.tipoAtendimento = dados["tipo_atendimento"]
        atendimento.valor = self.obter_valor_atendimento(
            dados["tipo_atendimento"]
        )
        self.atualizar_atendimentos()
        self.__controladorGeral.controlador_pagamento.atualizar_pagamentos()
        self.__controladorGeral.controlador_procedimento.atualizar_procedimentos()
        self.__tela_atendimento.mostra_mensagem(
            "Atendimento atualizado com sucesso."
        )

    def remover_atendimento(self):
        atendimentos = self.atendimentos
        if not atendimentos:
            self.__tela_atendimento.mostra_mensagem(
                "Nenhum atendimento cadastrado."
            )
            return

        atendimento = self.__tela_atendimento.seleciona_atendimento(
            atendimentos
        )
        if atendimento is None:
            return

        self.__controladorGeral.controlador_pagamento.remover_do_atendimento(
            atendimento
        )
        self.__controladorGeral.controlador_procedimento.remover_do_atendimento(
            atendimento
        )
        self.__repositorio.remove(atendimento)
        self.__tela_atendimento.mostra_mensagem(
            "Atendimento removido com sucesso."
        )

    def obter_valor_atendimento(self, tipoAtendimento):

        valores = {
            "Consulta": 100,
            "Exame": 150,
            "Retorno": 70,
            "Outro": 120
        }

        return valores.get(tipoAtendimento)