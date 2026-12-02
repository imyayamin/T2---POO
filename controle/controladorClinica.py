from entidade.clinica import Clinica
from limite.telaClinica import TelaClinica
from persistencia.clinicaDAO import ClinicaDAO
from exceptions.exceptions import (
    EntradaInvalidaException,
    ListaVaziaException,
    ClinicaRepetidaException,
    HorarioInvalidoException,
)

class ControladorClinica:

    def __init__(self, controladorGeral):
        self.__repositorio = ClinicaDAO()
        self.__tela_clinica = TelaClinica()
        self.__controladorGeral = controladorGeral

    @property
    def clinicas(self):
        return self.__repositorio.get_all()

    def pega_clinica_por_nome(self, nome: str):
        return self.__repositorio.get(nome)

    def incluir_clinica(self):
        try:
            dados_clinica = self.__tela_clinica.pega_dados_clinica()
        except (EntradaInvalidaException, ValueError) as e:
            self.__tela_clinica.mostra_mensagem(str(e))
            return

        if dados_clinica is None:
            return

        try:
            horario_inicial = dados_clinica["horario_inicial"]
            horario_final = dados_clinica["horario_final"]
            nome = dados_clinica["nome"]

            horarios_validos = (
                isinstance(horario_inicial, int)
                and not isinstance(horario_inicial, bool)
                and isinstance(horario_final, int)
                and not isinstance(horario_final, bool)
                and 0 <= horario_inicial < 24
                and 1 <= horario_final <= 24
                and horario_inicial < horario_final
            )
            if not horarios_validos:
                raise HorarioInvalidoException()

            if self.pega_clinica_por_nome(nome) is not None:
                raise ClinicaRepetidaException(nome)

            nova_clinica = Clinica(
                nome,
                dados_clinica["cidade"],
                dados_clinica["descricao"],
                horario_inicial,
                horario_final
            )
            self.__repositorio.add(nova_clinica)
            self.__tela_clinica.mostra_mensagem("Clínica cadastrada com sucesso!")

        except (HorarioInvalidoException, ClinicaRepetidaException) as e:
            self.__tela_clinica.mostra_mensagem(str(e))

    def listar_clinicas(self, permitir_selecao=False):
        clinicas = self.clinicas
        if not clinicas:
            raise ListaVaziaException("clínicas")
        clinica_selecionada = self.__tela_clinica.lista_clinicas(
            clinicas,
            permitir_selecao=permitir_selecao,
        )
        if permitir_selecao:
            return clinica_selecionada
        return clinicas

    def remover_clinica(self):
        try:
            clinica = self.listar_clinicas(permitir_selecao=True)
        except ListaVaziaException as e:
            self.__tela_clinica.mostra_mensagem(str(e))
            return

        if clinica is None:
            return

        self.__repositorio.remove(clinica.nome)
        self.__tela_clinica.mostra_mensagem("Clínica removida com sucesso!")

    def retornar(self):
        self.__controladorGeral.abre_tela()

    def abre_tela(self):
        lista_opcoes = {
            1: self.listar_clinicas,
            2: self.incluir_clinica,
            3: self.remover_clinica,
            0: self.retornar,
        }
        while True:
            opcao = self.__tela_clinica.tela_opcoes()
            funcao = lista_opcoes.get(opcao)

            try:
                if funcao is None:
                    raise ValueError("Opção inválida.")
                funcao()
            except EntradaInvalidaException as e:
                self.__tela_clinica.mostra_mensagem(str(e))
            except ValueError as e:
                self.__tela_clinica.mostra_mensagem(str(e))
            except ListaVaziaException as e:
                self.__tela_clinica.mostra_mensagem(str(e))
    