from abc import ABC
import pickle

class DAO(ABC):
    def __init__(self, datasource = ' '):
        self.__datasource = datasource
        self.__cache = {}
        try:
            self.__load()
        except FileNotFoundError:
            self.__dump()
    
    def __dump(self):
        pickle.dump(self.__cache, open(self.__datasource, 'wb'))
    
    def __load(self):
        self.__cache = pickle.load(open(self.__datasource, 'rb'))
    
    def add(self, key, obj):
        self.__cache[key] = obj
        self.__dump()

    def get(self, key):
        try:
            return self.__cache[key]
        except KeyError:
            pass
    
    def remove(self, key):
        try:
            del self.__cache[key]
            self.__dump()
        except KeyError:
            pass

    def get_all(self):
        list_return = []
        for value in self.__cache.values():
            list_return.append(value)
        return list_return