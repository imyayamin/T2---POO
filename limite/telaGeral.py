import FreeSimpleGUI as sg

from limite.tema import COR_DESTAQUE, aplicar_tema


class TelaGeral:
    def tela_opcoes(self):
        aplicar_tema()
        layout = [
            [
                sg.Text(
                    "Gestão da Clínica",
                    font=("Segoe UI", 18, "bold"),
                    text_color=COR_DESTAQUE,
                    justification="center",
                    expand_x=True,
                )
            ],
            [sg.Button("Pacientes", size=(32, 2), key="-PACIENTES-")],
            [sg.Button("Profissionais", size=(32, 2), key="-PROFISSIONAIS-")],
            [sg.Button("Clínicas", size=(32, 2), key="-CLINICAS-")],
            [sg.Button("Atendimentos", size=(32, 2), key="-ATENDIMENTOS-")],
            [sg.Button("Registrar pagamento", size=(32, 2), key="-PAGAMENTOS-")],
            [sg.Button("Relatórios", size=(32, 2), key="-RELATORIOS-")],
            [sg.Button("Registrar procedimento", size=(32, 2), key="-PROCEDIMENTOS-")],
            [sg.Button("Sair", size=(32, 2), key="-SAIR-")],
        ]

        janela = sg.Window(
            "Clínica",
            layout,
            element_justification="center",
        )
        evento, _ = janela.read()
        janela.close()

        opcoes = {
            "-PACIENTES-": 1,
            "-PROFISSIONAIS-": 2,
            "-CLINICAS-": 3,
            "-ATENDIMENTOS-": 4,
            "-PAGAMENTOS-": 5,
            "-RELATORIOS-": 6,
            "-PROCEDIMENTOS-": 7,
            "-SAIR-": 0,
            sg.WIN_CLOSED: 0,
        }
        return opcoes.get(evento)
