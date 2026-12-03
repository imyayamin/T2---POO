from limite.telaProfissional import TelaProfissional
from entidade.profissional import Profissional
from persistencia.profissionalDAO import ProfissionalDAO
from exceptions.exceptions import (
    EntradaInvalidaException,
    ListaVaziaException,
    ProfissionalNaoEncontradoException,
    ProfissionalRepetidoException,
)


class ControladorProfissional:

    def __init__(self, controladorGeral):
        self.__repositorio = ProfissionalDAO()
        self.__tela_profissional = TelaProfissional()
        self.__controladorGeral = controladorGeral

    @property
    def profissionais(self):
        return self.__repositorio.get_all()

    def pega_profissional_por_cpf(self, cpf: str):
        return self.__repositorio.get(cpf)

    def incluir_profissional(self):
        try:
            dados_profissional = self.__tela_profissional.pega_dados_profissional()
        except (EntradaInvalidaException, ValueError) as e:
            self.__tela_profissional.mostra_mensagem(str(e))
            return
        if dados_profissional is None:
            return

        try:
            if self.pega_profissional_por_cpf(dados_profissional["cpf"]) is not None:
                raise ProfissionalRepetidoException(dados_profissional["cpf"])

            profissional = Profissional(
                dados_profissional["nome"],
                dados_profissional["celular"],
                dados_profissional["cpf"],
                dados_profissional["especialidade"],
                dados_profissional["registro_profissional"],
            )
            self.__repositorio.add(profissional)
            self.__tela_profissional.mostra_mensagem(
                "Profissional cadastrado com sucesso!"
            )
        except ProfissionalRepetidoException as e:
            self.__tela_profissional.mostra_mensagem(str(e))

    def alterar_profissional(self):
        profissional = self.lista_profissionais(permitir_selecao=True)
        if profissional is None:
            return

        try:
            if(profissional is not None):
                novos_dados_profissional = self.__tela_profissional.pega_dados_profissional()
                if novos_dados_profissional is None:
                    return

                cpf_antigo = profissional.cpf
                cpf_novo = novos_dados_profissional["cpf"]
                profissional_com_cpf = self.pega_profissional_por_cpf(cpf_novo)
                if (
                    profissional_com_cpf is not None
                    and profissional_com_cpf is not profissional
                ):
                    raise ProfissionalRepetidoException(cpf_novo)

                profissional.nome = novos_dados_profissional["nome"]
                profissional.celular = novos_dados_profissional["celular"]
                profissional.cpf = cpf_novo
                profissional.especialidade = novos_dados_profissional["especialidade"]
                profissional.registro_profissional = novos_dados_profissional["registro_profissional"]
                cpf_alterado = cpf_antigo != cpf_novo
                if cpf_alterado:
                    self.__repositorio.remove(cpf_antigo)
                self.__repositorio.add(profissional)
                if cpf_alterado:
                    self.__controladorGeral.controlador_atendimento.atualizar_atendimentos()
                    self.__controladorGeral.controlador_pagamento.atualizar_pagamentos()
                    self.__controladorGeral.controlador_procedimento.atualizar_procedimentos()
                self.__tela_profissional.mostra_mensagem("Profissional atualizado com sucesso!")
        except (EntradaInvalidaException, ValueError) as e:
            self.__tela_profissional.mostra_mensagem(str(e))
        except ProfissionalRepetidoException as e:
            self.__tela_profissional.mostra_mensagem(str(e))
        except ProfissionalNaoEncontradoException as e:
            self.__tela_profissional.mostra_mensagem(str(e))

    def lista_profissionais(self, permitir_selecao=False):
        profissionais = self.profissionais
        if not profissionais:
            raise ListaVaziaException("profissionais")
        resultado = self.__tela_profissional.lista_profissionais(
            profissionais,
            permitir_selecao=permitir_selecao,
        )
        if permitir_selecao:
            return resultado
        return profissionais

    def excluir_profissional(self):
        profissional = self.lista_profissionais(permitir_selecao=True)
        if profissional is None:
            return

        try:
            cpf_confirmacao = self.__tela_profissional.seleciona_profissional(
                profissional
            )
        except (EntradaInvalidaException, ValueError) as e:
            self.__tela_profissional.mostra_mensagem(str(e))
            return
        if cpf_confirmacao is None:
            return
        if cpf_confirmacao != profissional.cpf:
            self.__tela_profissional.mostra_mensagem(
                "O CPF informado não corresponde ao profissional selecionado."
            )
            return

        try:
            if self.pega_profissional_por_cpf(profissional.cpf) is None:
                raise ProfissionalNaoEncontradoException(profissional.cpf)
            self.__repositorio.remove(profissional.cpf)
            self.__tela_profissional.mostra_mensagem(
                "Profissional removido com sucesso!"
            )
        except ProfissionalNaoEncontradoException as e:
            self.__tela_profissional.mostra_mensagem(str(e))

    def retornar(self):
        self.__controladorGeral.abre_tela()

    def abre_tela(self):
        lista_opcoes = {
            1: self.lista_profissionais,
            2: self.incluir_profissional,
            3: self.alterar_profissional,
            4: self.excluir_profissional,
            0: self.retornar,
        }

        while True:
            opcao = self.__tela_profissional.tela_opcoes()
            funcao = lista_opcoes.get(opcao)
            try:
                if funcao is None:
                    raise ValueError("Opção inválida.")
                funcao()
            except EntradaInvalidaException as e:
                self.__tela_profissional.mostra_mensagem(str(e))
            except ValueError as e:
                self.__tela_profissional.mostra_mensagem(str(e))
            except ListaVaziaException as e:
                self.__tela_profissional.mostra_mensagem(str(e))
        