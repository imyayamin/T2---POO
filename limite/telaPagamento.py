from datetime import date
import FreeSimpleGUI as sg
from entidade.pagamentoCartao import PagamentoCartao
from entidade.pagamentoDinheiro import PagamentoDinheiro
from entidade.pagamentoPix import PagamentoPix
from limite.tema import COR_DESTAQUE, aplicar_tema


class TelaPagamento:
    def tela_opcoes(self):
        aplicar_tema()
        layout = [
            [
                sg.Text(
                    "Pagamentos",
                    font=("Segoe UI", 16, "bold"),
                    text_color=COR_DESTAQUE,
                    justification="center",
                    expand_x=True,
                )
            ],
            [sg.Button("Realizar pagamento", size=(28, 2), key="-CADASTRAR-")],
            [sg.Button("Listar pagamentos", size=(28, 2), key="-LISTAR-")],
            [sg.Button("Alterar pagamento", size=(28, 2), key="-EDITAR-")],
            [sg.Button("Remover pagamento", size=(28, 2), key="-REMOVER-")],
            [sg.Button("Voltar", size=(28, 2), key="-VOLTAR-")],
        ]

        janela = sg.Window("Pagamentos", layout, element_justification="center")
        evento, _ = janela.read()
        janela.close()

        opcoes = {
            "-CADASTRAR-": 1,
            "-LISTAR-": 2,
            "-EDITAR-": 3,
            "-REMOVER-": 4,
            "-VOLTAR-": 0,
            sg.WIN_CLOSED: 0,
        }
        return opcoes.get(evento)

    def pega_dados_pagamento(self, atendimentos):
        atendimento = self.seleciona_atendimento(atendimentos)
        if atendimento is None:
            return None

        aplicar_tema()
        tipos = {
            "Dinheiro": "1",
            "PIX": "2",
            "Cartão de crédito": "3",
        }
        layout = [
            [
                sg.Text(
                    f"Atendimento: {atendimento.paciente.nome} | "
                    f"Saldo: R$ {atendimento.calcular_valor_restante():.2f}"
                )
            ],
            [sg.Text("Data do pagamento (AAAA-MM-DD)")],
            [sg.Input(key="-DATA-", default_text=date.today().isoformat())],
            [sg.Text("Forma de pagamento")],
            [
                sg.Combo(
                    list(tipos),
                    default_value="Dinheiro",
                    readonly=True,
                    enable_events=True,
                    key="-TIPO-",
                )
            ],
            [sg.Text("Valor pago (R$)")],
            [sg.Input(key="-VALOR-")],
            [sg.Text("CPF do pagador (11 dígitos)", key="-CPF-LABEL-", visible=False)],
            [sg.Input(key="-CPF-", visible=False)],
            [sg.Text("Número do cartão (16 dígitos)", key="-CARTAO-LABEL-", visible=False)],
            [sg.Input(key="-CARTAO-", visible=False)],
            [sg.Text("Bandeira", key="-BANDEIRA-LABEL-", visible=False)],
            [
                sg.Combo(
                    ["visa", "mastercard", "elo"],
                    default_value="visa",
                    readonly=True,
                    key="-BANDEIRA-",
                    visible=False,
                )
            ],
            [sg.Text("Parcelas", key="-PARCELAS-LABEL-", visible=False)],
            [
                sg.Combo(
                    ["1", "2", "3"],
                    default_value="1",
                    readonly=True,
                    key="-PARCELAS-",
                    visible=False,
                )
            ],
            [
                sg.Button("Confirmar", key="-CONFIRMAR-"),
                sg.Button("Cancelar", key="-CANCELAR-"),
            ],
        ]
        janela = sg.Window(
            "Realizar pagamento",
            layout,
            modal=True,
            resizable=True,
        )

        while True:
            evento, valores = janela.read()
            if evento in (sg.WIN_CLOSED, "-CANCELAR-"):
                janela.close()
                return None

            if evento == "-TIPO-":
                eh_pix = valores["-TIPO-"] == "PIX"
                eh_cartao = valores["-TIPO-"] == "Cartão de crédito"
                for chave in ("-CPF-LABEL-", "-CPF-"):
                    janela[chave].update(visible=eh_pix)
                for chave in (
                    "-CARTAO-LABEL-",
                    "-CARTAO-",
                    "-BANDEIRA-LABEL-",
                    "-BANDEIRA-",
                    "-PARCELAS-LABEL-",
                    "-PARCELAS-",
                ):
                    janela[chave].update(visible=eh_cartao)
                janela.refresh()
                continue

            if evento != "-CONFIRMAR-":
                continue

            try:
                data_pagamento = date.fromisoformat(valores["-DATA-"].strip())
                valor_pago = float(valores["-VALOR-"].strip().replace(",", "."))
            except (AttributeError, ValueError):
                self.mostrar_mensagem(
                    "Informe uma data válida (AAAA-MM-DD) e um valor numérico."
                )
                continue

            try:
                int(valor_pago)
            except (OverflowError, ValueError):
                self.mostrar_mensagem("O valor deve ser maior que zero.")
                continue

            if valor_pago <= 0:
                self.mostrar_mensagem("O valor deve ser maior que zero.")
                continue

            tipo = tipos[valores["-TIPO-"]]
            dados = {
                "tipo": tipo,
                "data_pagamento": data_pagamento,
                "atendimento": atendimento,
                "paciente": atendimento.paciente,
                "valor_pago": valor_pago,
            }

            if tipo == "2":
                cpf_digitado = valores["-CPF-"].strip()
                cpf_pagador = ""
                for caractere in cpf_digitado:
                    if caractere != "." and caractere != "-" and caractere != " ":
                        cpf_pagador += caractere
                if len(cpf_pagador) != 11:
                    self.mostrar_mensagem(
                        "CPF inválido. Informe os 11 dígitos do CPF."
                    )
                    continue
                try:
                    int(cpf_pagador)
                except ValueError:
                    self.mostrar_mensagem(
                        "CPF inválido. Informe os 11 dígitos do CPF."
                    )
                    continue
                dados["cpf_pagador"] = cpf_pagador
            elif tipo == "3":
                numero_digitado = valores["-CARTAO-"].strip()
                numero_cartao = ""
                for caractere in numero_digitado:
                    if caractere != "-" and caractere != " ":
                        numero_cartao += caractere
                if len(numero_cartao) != 16:
                    self.mostrar_mensagem(
                        "Número inválido. Informe os 16 dígitos do cartão."
                    )
                    continue
                try:
                    int(numero_cartao)
                except ValueError:
                    self.mostrar_mensagem(
                        "Número inválido. Informe os 16 dígitos do cartão."
                    )
                    continue
                dados["numero_cartao"] = numero_cartao
                dados["bandeira"] = valores["-BANDEIRA-"]
                dados["parcelas"] = int(valores["-PARCELAS-"])

            janela.close()
            return dados

    def seleciona_atendimento(self, atendimentos):
        if not atendimentos:
            self.mostrar_mensagem("Nenhum atendimento cadastrado.")
            return None
        return self.__mostra_lista(
            atendimentos,
            "Selecione um atendimento",
            self.__formata_atendimento,
            permitir_selecao=True,
        )

    def seleciona_pagamento(self, registros):
        if not registros:
            self.mostrar_mensagem("Nenhum pagamento cadastrado.")
            return None
        return self.__mostra_lista(
            registros,
            "Selecione um pagamento",
            self.__formata_registro_pagamento,
            permitir_selecao=True,
        )

    def lista_pagamentos(self, registros):
        if not registros:
            self.mostrar_mensagem("Nenhum pagamento cadastrado.")
            return
        self.__mostra_lista(
            registros,
            "Pagamentos cadastrados",
            self.__formata_registro_pagamento,
        )

    def confirmar_remocao(self):
        aplicar_tema()
        resposta = sg.popup_yes_no(
            "Confirma a remoção do pagamento?",
            title="Confirmar remoção",
        )
        return resposta == "Yes"

    def mostrar_mensagem(self, mensagem):
        aplicar_tema()
        sg.popup_ok(str(mensagem), title="Pagamento")

    def __mostra_lista(
        self,
        itens,
        titulo,
        formatador,
        permitir_selecao=False,
    ):
        linhas = [
            f"{indice} - {formatador(item)}"
            for indice, item in enumerate(itens, start=1)
        ]
        chave_lista = "-ITENS-"
        aplicar_tema()
        layout = [
            [
                sg.Text(
                    titulo,
                    font=("Segoe UI", 14, "bold"),
                    text_color=COR_DESTAQUE,
                )
            ],
            [
                sg.Listbox(
                    linhas,
                    size=(82, 12),
                    expand_x=True,
                    expand_y=True,
                    key=chave_lista,
                    enable_events=permitir_selecao,
                )
            ],
            [
                sg.Button("Fechar", key="-FECHAR-"),
                sg.Button("Selecionar", key="-SELECIONAR-", visible=False),
            ],
        ]
        janela = sg.Window(titulo, layout, modal=True, resizable=True)

        while True:
            evento, valores = janela.read()
            if evento in (sg.WIN_CLOSED, "-FECHAR-"):
                janela.close()
                return None

            if permitir_selecao and evento == chave_lista:
                janela["-SELECIONAR-"].update(
                    visible=bool(valores[chave_lista])
                )
            elif (
                permitir_selecao
                and evento == "-SELECIONAR-"
                and valores[chave_lista]
            ):
                indice = int(valores[chave_lista][0].split(" - ", 1)[0]) - 1
                item = itens[indice]
                janela.close()
                return item

    def __formata_atendimento(self, atendimento):
        return (
            f"{atendimento.data.isoformat()} às "
            f"{atendimento.horario_inicio.strftime('%H:%M')} | "
            f"Paciente: {atendimento.paciente.nome} | "
            f"Saldo: R$ {atendimento.calcular_valor_restante():.2f}"
        )

    def __formata_registro_pagamento(self, registro):
        pagamento, atendimento = registro
        tipo, detalhe = self.__detalhes_pagamento(pagamento)
        return (
            f"{pagamento.data_pagamento.isoformat()} | {tipo} | "
            f"R$ {pagamento.valor_pago:.2f} | "
            f"Paciente: {pagamento.paciente.nome} | "
            f"Atendimento: {atendimento.data.isoformat()} "
            f"{atendimento.horario_inicio.strftime('%H:%M')}{detalhe}"
        )

    def __detalhes_pagamento(self, pagamento):
        if isinstance(pagamento, PagamentoPix):
            return "PIX", f" | CPF pagador: {pagamento.cpf_pagador}"
        if isinstance(pagamento, PagamentoCartao):
            return (
                "Cartão",
                f" | final {pagamento.ultimos_digitos_cartao} "
                f"| {pagamento.bandeira} | {pagamento.parcela}x",
            )
        if isinstance(pagamento, PagamentoDinheiro):
            return "Dinheiro", ""
        return "Outro", ""
