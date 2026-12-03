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
        pickle.dump(self.__cache, self.__datasource.open("wb"))

    def __load(self):
        self.__cache = pickle.load(self.__datasource.open("rb"))
    
    def add(self, key, obj):
        self.__cache[key] = obj
        self.__dump()

    def get(self, key):
        try:
            return self.__cache.get(key)
        except KeyError:
            pass

    def remove(self, key):
        try:
            self.__cache.pop(key)
            self.__dump()
        except KeyError:
            pass

    def get_all(self):
        objetos = []
        for chave in self.__cache:
            objetos.append(self.__cache[chave])
        return objetos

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