from math import isfinite

import FreeSimpleGUI as sg

from limite.tema import COR_DESTAQUE, aplicar_tema


class TelaProcedimento:
    def escolher_atendimento(self, atendimentos):
        return self.__selecionar_item(
            atendimentos,
            "Selecione um atendimento",
            "Nenhum atendimento cadastrado.",
            self.__formata_atendimento,
        )

    def escolher_profissional(self, profissionais):
        return self.__selecionar_item(
            profissionais,
            "Selecione o profissional responsável",
            "Nenhum profissional cadastrado.",
            self.__formata_profissional,
        )

    def informar_descricao(self):
        aplicar_tema()
        layout = [
            [sg.Text("Descrição do procedimento")],
            [sg.Input(key="-DESCRICAO-", expand_x=True)],
            [
                sg.Button("Confirmar", key="-CONFIRMAR-"),
                sg.Button("Cancelar", key="-CANCELAR-"),
            ],
        ]
        janela = sg.Window("Descrição do procedimento", layout, modal=True)
        evento, valores = janela.read()
        janela.close()

        if evento != "-CONFIRMAR-":
            return None
        return valores["-DESCRICAO-"].strip()

    def informar_custo(self):
        aplicar_tema()
        layout = [
            [sg.Text("Custo do procedimento (R$)")],
            [sg.Input(key="-CUSTO-", expand_x=True)],
            [
                sg.Button("Confirmar", key="-CONFIRMAR-"),
                sg.Button("Cancelar", key="-CANCELAR-"),
            ],
        ]
        janela = sg.Window("Custo do procedimento", layout, modal=True)

        while True:
            evento, valores = janela.read()
            if evento in (sg.WIN_CLOSED, "-CANCELAR-"):
                janela.close()
                return None
            if evento != "-CONFIRMAR-":
                continue

            try:
                custo = float(valores["-CUSTO-"].strip().replace(",", "."))
            except (AttributeError, ValueError):
                self.mostra_mensagem("Digite um custo numérico válido.")
                continue

            if not isfinite(custo) or custo <= 0:
                self.mostra_mensagem("O custo deve ser maior que zero.")
                continue

            janela.close()
            return custo

    def mostra_mensagem(self, mensagem):
        aplicar_tema()
        sg.popup_ok(str(mensagem), title="Procedimento")

    def __selecionar_item(self, itens, titulo, mensagem_vazia, formatador):
        if not itens:
            self.mostra_mensagem(mensagem_vazia)
            return None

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
                    size=(78, 12),
                    expand_x=True,
                    expand_y=True,
                    key=chave_lista,
                    enable_events=True,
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

            if evento == chave_lista:
                janela["-SELECIONAR-"].update(
                    visible=bool(valores[chave_lista])
                )
            elif evento == "-SELECIONAR-" and valores[chave_lista]:
                indice = int(valores[chave_lista][0].split(" - ", 1)[0]) - 1
                item = itens[indice]
                janela.close()
                return item

    def __formata_atendimento(self, atendimento):
        return (
            f"Paciente: {atendimento.paciente.nome} | "
            f"Data: {atendimento.data.isoformat()} | "
            f"Tipo: {atendimento.tipoAtendimento}"
        )

    def __formata_profissional(self, profissional):
        return (
            f"{profissional.nome} | CPF: {profissional.cpf} | "
            f"Especialidade: {profissional.especialidade}"
        )
