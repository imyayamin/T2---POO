import FreeSimpleGUI as sg


COR_DESTAQUE = "#C4B5FD"


def aplicar_tema():
    sg.theme("Dark")
    sg.set_options(
        background_color="#0D0B12",
        text_color="#F5F3FA",
        element_text_color="#F5F3FA",
        button_color=("#FFFFFF", "#6D28D9"),
        element_background_color="#0D0B12",
        text_element_background_color="#0D0B12",
        input_elements_background_color="#211A2B",
        input_text_color="#F5F3FA",
        scrollbar_color="#8B5CF6",
        font=("Segoe UI", 10),
        element_padding=(8, 6),
        border_width=0,
    )
