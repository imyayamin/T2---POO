from abc import ABC, abstractmethod
import pickle
from pathlib import Path

class DAO(ABC):
    def __init__(self, datasource):
        self.__datasource = Path(datasource)
        self.__datasource.parent.mkdir(parents=True, exist_ok=True)
        self.__cache = {}
        try:
            self.__load()
        except FileNotFoundError:
            self.__dump()

    def __dump(self):
        with self.__datasource.open("wb") as arquivo:
            pickle.dump(self.__cache, arquivo)

    def __load(self):
        with self.__datasource.open("rb") as arquivo:
            cache = pickle.load(arquivo)
        if not isinstance(cache, dict):
            raise ValueError(
                f"Os dados em {self.__datasource} não possuem o formato esperado."
            )
        self.__cache = cache
    
    @abstractmethod
    def add(self, key, obj):
        self.__cache[key] = obj
        self.__dump()

    def get(self, key):
        return self.__cache.get(key)

    def remove(self, key):
        if key not in self.__cache:
            return None
        objeto = self.__cache.pop(key)
        self.__dump()
        return objeto

    def get_all(self):
        return list(self.__cache.values())

    def salvar(self):
        self.__dump()

    def _proxima_chave_inteira(self):
        chaves = [
            chave
            for chave in self.__cache
            if isinstance(chave, int) and not isinstance(chave, bool)
        ]
        return max(chaves, default=0) + 1

    def _remove_por_identidade(self, objeto):
        for chave, armazenado in self.__cache.items():
            if armazenado is objeto:
                return self.remove(chave)
        return None