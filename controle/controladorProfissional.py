from limite.telaProfissional import TelaProfissional
from entidade.profissional import Profissional
from persistencia.repositorioProfissional import RepositorioProfissional
from exceptions.exceptions import (
    EntradaInvalidaException,
    ListaVaziaException,
    ProfissionalNaoEncontradoException,
    ProfissionalRepetidoException,
)


class ControladorProfissional:

    def __init__(self, controladorGeral):
        self.__repositorio = RepositorioProfissional()
        self.__profissionais = self.__repositorio.carregar()
        self.__tela_profissional = TelaProfissional()
        self.__controladorGeral = controladorGeral

    @property
    def profissionais(self):
        return self.__profissionais

    def pega_profissional_por_cpf(self, cpf: int):
        for profissional in self.__profissionais:
            if profissional.cpf == cpf:
                return profissional
        return None

    def incluir_profissional(self):
        # Linha anterior comentada: agora o formulário gráfico permite cancelar
        # e retorna None nesse caso, então os dados precisam ser conferidos.
        # dados_profissional = self.__tela_profissional.pega_dados_profissional()
        try:
            dados_profissional = self.__tela_profissional.pega_dados_profissional()
        except (EntradaInvalidaException, ValueError) as e:
            self.__tela_profissional.mostra_mensagem(str(e))
            return
        if dados_profissional is None:
            return
        p = self.pega_profissional_por_cpf(dados_profissional["cpf"])

        try:
            if p is None:
                profissional = Profissional(
                dados_profissional["nome"],
                dados_profissional["celular"],
                dados_profissional["cpf"],
                dados_profissional["especialidade"],
                dados_profissional["registro_profissional"]
                )
                self.__profissionais.append(profissional)
                self.__repositorio.salvar(self.__profissionais)
            else:
                raise ProfissionalRepetidoException(dados_profissional["cpf"])
        except ProfissionalRepetidoException as e:
            self.__tela_profissional.mostra_mensagem(e)


    def alterar_profissional(self):
        # Linhas anteriores comentadas: antes, a lista apenas era exibida e o
        # CPF era digitado em outra janela; agora a lista retorna o selecionado.
        # self.lista_profissionais()
        # cpf_profissional = self.__tela_profissional.seleciona_profissional()
        # profissional = self.pega_profissional_por_cpf(cpf_profissional)
        profissional = self.lista_profissionais(permitir_selecao=True)
        if profissional is None:
            return

        try:
            if(profissional is not None):
                novos_dados_profissional = self.__tela_profissional.pega_dados_profissional()
                if novos_dados_profissional is None:
                    return
                profissional.nome = novos_dados_profissional["nome"]
                profissional.celular = novos_dados_profissional["celular"]
                profissional.cpf = novos_dados_profissional["cpf"]
                profissional.especialidade = novos_dados_profissional["especialidade"]
                profissional.registro_profissional = novos_dados_profissional["registro_profissional"]
                self.__repositorio.salvar(self.__profissionais)
                self.__tela_profissional.mostra_mensagem("Profissional atualizado com sucesso!")
        except (EntradaInvalidaException, ValueError) as e:
            self.__tela_profissional.mostra_mensagem(str(e))
        except ProfissionalNaoEncontradoException as e:
            self.__tela_profissional.mostra_mensagem(e)

    def lista_profissionais(self, permitir_selecao=False):
        if not self.__profissionais:
            raise ListaVaziaException("profissionais")
        resultado = self.__tela_profissional.lista_profissionais(
            self.__profissionais,
            permitir_selecao=permitir_selecao,
        )
        if permitir_selecao:
            return resultado
        return self.__profissionais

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
            if profissional is not None:
                self.__profissionais.remove(profissional)
                self.__repositorio.salvar(self.__profissionais)
                self.__tela_profissional.mostra_mensagem("Profissional removido com sucesso!")
                self.lista_profissionais()
        except ProfissionalNaoEncontradoException as e:
            self.__tela_profissional.mostra_mensagem(e)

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
        