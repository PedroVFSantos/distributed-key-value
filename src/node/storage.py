# src/node/storage.py


class LocalStorage:
    def __init__(self):
        self._data = {}

    def set(self, key, value):
        self._data[key] = value
        return True

    def get(self, key):
        return self._data.get(key, "Chave não encontrada")