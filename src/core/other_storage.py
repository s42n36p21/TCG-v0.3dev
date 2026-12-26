from typing import Dict, Any, List, Optional, Protocol
from uuid import uuid4
from .tools.logger import core_log

class StorageMember(Protocol):
    def on_update(self, name: str, value: Any) -> None:
        """Получение информации об обновлении значения в хранилище"""
        pass

    def on_delete(self, name: str) -> None:
        """Получение информации о том, что значение удалили"""
        pass


class NULL:
    """Неинициализированное значение"""
    
    def __repr__(self) -> str:
        return "NULL"


def is_null(value: Any) -> bool:
    return isinstance(value, NULL)


class Storage:
    _values: Dict[str, Any]
    _members: Dict[str, List[StorageMember]]

    def __init__(self) -> None:
        core_log.info(f"Создано новое хранилище {self}")
        self._values = {}
        self._members = {}

    def on(self, member: StorageMember, name: str) -> None:
        """Подключиться на уведомление о состоянии данных в хранилище по адресу"""
        if name not in self._members:
            core_log.debug(f'Создано новое поле для {name} в хранилище {self}')
            self._members[name] = []
        
        core_log.info(f'{member} подключается к storage {self} на name="{name}"')
        if member not in self._members[name]:
            self._members[name].append(member)
        else:
            core_log.warning(f'{member} уже подключен к {self} на name="{name}"')

    def off(self, member: StorageMember, name: str) -> None:
        """Отключиться от уведомлений о состоянии данных в хранилище по адресу"""
        members = self._members.get(name, [])
        core_log.info(f'{member} отключается от storage {self} на name="{name}"')
        
        if member in members:
            members.remove(member)
            core_log.debug(f'{member} успешно отключен от {name} в {self}')
            
            if not members:
                core_log.debug(f'Удаление пустого списка подписчиков для {name} в {self}')
                del self._members[name]
        else:
            core_log.debug(f'{member} не найден среди подписчиков {name} в {self}')

    def set(self, name: str, value: Any) -> None:
        """Установить значение в хранилище"""
        old_value = self._values.get(name, NULL())
        self._values[name] = value
        core_log.info(f"В storage {self} изменили {name} с {old_value} на {value}")
        
        if name in self._members:
            for subs in self._members[name]:
                try:
                    subs.on_update(name, value)
                except Exception as e:
                    core_log.error(f"Ошибка при уведомлении {subs} об обновлении {name}: {e}")
        else:
            core_log.debug(f"Нет подписчиков для уведомления об обновлении {name}")

    def get(self, name: str) -> Any:
        """Получить значение из хранилища"""
        value = self._values.get(name, NULL())
        if is_null(value):
            core_log.debug(f"Запрошено несуществующее значение {name} из {self}")
        return value

    def delete(self, name: str) -> Any:
        """Стереть значение из хранилища"""
        if name not in self._values:
            core_log.warning(f"Попытка удалить несуществующее значение {name} из {self}")
            return None
        if name in self._members:
            for subs in self._members[name].copy():
                try:
                    subs.on_delete(name)
                except Exception as e:
                    core_log.error(f"Ошибка при уведомлении {subs} об удалении {name}: {e}")
            del self._members[name]
        
        deleted_value = self._values.pop(name)
        core_log.info(f"Из storage {self} удалили {name} со значением {deleted_value}")
        return deleted_value

    def get_var(self, name: Optional[str] = None) -> 'Var':
        """Создать переменную, привязанную к хранилищу"""
        return Var(self, name)

    def __repr__(self) -> str:
        return f'Storage:{id(self)}'


class Var(StorageMember):
    _storage: Storage
    _name: str
    _value: Any = NULL()

    def __init__(self, storage: Storage, name: Optional[str] = None) -> None:
        self._storage = storage
        self._name = name
        if name is None:
            name = str(uuid4())
            core_log.debug(f"Сгенерировано автоматическое имя {name} для Var {self}")
        
        storage.on(self, name)
        self._value = storage.get(name)
        core_log.info(f"Создана переменная {self} с начальным значением {self._value}")

    def set(self, value: Any) -> None:
        """Установить значение переменной"""
        core_log.debug(f"Var {self} устанавливает значение {value}")
        self._storage.set(self._name, value)

    def get(self) -> Any:
        """Получить текущее значение переменной"""
        return self._value

    def delete(self) -> None:
        """Удалить переменную из хранилища"""
        core_log.info(f"Var {self} удаляется из хранилища")
        self._storage.off(self, self._name)

    def get_name(self) -> str:
        return self._name

    def on_update(self, name: str, value: Any) -> None:
        core_log.debug(f"Var {self} получил уведомление об обновлении {name} на {value}")
        self._value = value

    def on_delete(self, name: str) -> None:
        core_log.debug(f"Var {self} получил уведомление об удалении {name}")
        self._value = NULL()

    def __del__(self) -> None:
        core_log.debug(f"Var {self} уничтожается, отключение от хранилища")
        try:
            self._storage.off(self, self._name)
        except Exception as e:
            core_log.error(f"Ошибка при отключении Var {self} от хранилища: {e}")

    def __repr__(self) -> str:
        return f'<Var name="{self._name}" value={self._value}>:{id(self)}'


class VarDescriptor:
    def __init__(self, storage: Storage, name: Optional[str] = None) -> None:
        self._storage = storage
        self._name = name
        core_log.debug(f"Создан дескриптор VarDescriptor для storage {storage} с name={name}")

    def __get__(self, instance: Optional[object], owner: type) -> Any:
        if instance is None:
            return self
        
        var = self._storage.get_var(self._name)
        value = var.get()
        core_log.debug(f"Descriptor: чтение {self._name} = {value} для {instance}")
        return value

    def __set__(self, instance: object, value: Any) -> None:
        core_log.debug(f"Descriptor: запись {self._name} = {value} для {instance}")
        var = self._storage.get_var(self._name)
        var.set(value)

    def __delete__(self, instance: object) -> None:
        core_log.info(f"Descriptor: удаление {self._name} для {instance}")
        var = self._storage.get_var(self._name)
        var.delete()
