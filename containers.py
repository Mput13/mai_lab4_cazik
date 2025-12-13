import logging

class CasinoBalance(dict):
    """
    Словарь для хранения балансов с логированием изменений.
    """
    def __setitem__(self, key, value):
        old_val = self.get(key)
        super().__setitem__(key, value)
        if old_val is not None:
             logging.info(f"[BALANCE LOG] {key}: {old_val} -> {value}")
        else:
             logging.info(f"[BALANCE LOG] {key}: New Account -> {value}")

class EntityCollection(list):
    """
    Базовая коллекция для сущностей.
    Поддерживает индексацию, срезы и итерацию.
    """
    def __getitem__(self, item):
        result = super().__getitem__(item)
        if isinstance(item, slice):
            # При срезе возвращаем экземпляр той же коллекции, а не list
            return self.__class__(result)
        return result

    def get_by_name(self, name):
        for e in self:
            if e.name == name:
                return e
        return None

class PlayerCollection(EntityCollection):
    pass

class GooseCollection(EntityCollection):
    pass
