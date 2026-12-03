from persistencia.DAO import DAO


class RelatorioDAO(DAO):
    def __init__(self):
        super().__init__("relatorios.pkl")

    def add(self, tipo, relatorio):
        super().add(tipo, relatorio)

    def get(self, tipo):
        return super().get(tipo)

    def remove(self, tipo):
        return super().remove(tipo)
