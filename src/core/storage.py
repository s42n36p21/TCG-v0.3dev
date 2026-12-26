class NULL:
    '''Отсутствует элемент'''

class Storage:
    '''
    Хранилище. Документная модель. Серелизумая в JSON и Dict.
    Атомарные значения:
    - int, float, string, array[atomic]  
    object (Dict) являеться способом создавать струкруту атомарных значений.
     При изменении его значения, меняеться не он весь, а только указанные ключи
    Если необъодимо сохранить словарь как представление объекта,
     а не как путь, можно использовать array[object]
    '''

    root: dict

    def __init__(self, root=None):
        self.root = root or {}

    def get(self, expresion: dict):
        '''
        Получить значения элементов
        {
            key: default_value
        }
        '''            
        response = {}
        for key, value in expresion.items():
            element = self.root.get(key, NULL())      
            if isinstance(element, NULL):
                response.update({key: value})
            elif isinstance(element, dict):
                response.update({key: Storage(element).get(value) if isinstance(value, dict) else value})
            else:
                response.update({key: value if isinstance(value, dict) else element})
        return response
        
    def set(self, expresion: dict):
        '''
        Установить значения элементов
        {
            key: new_value   
        }
        '''
        for key, value in expresion.items():
            element = self.root.get(key, NULL())      
            if isinstance(element, NULL):
                self.root.update({key: value})
            elif isinstance(element, dict):
                Storage(element).set(value) if isinstance(value, dict) else self.root.update({key: value})
            else:
                self.root.update({key: value})
        
    def delete(self, expresion: dict):
        '''
        Удаление элементов
        {
            key: Any   
        }
        '''
        for key, value in expresion.items():
            element = self.root.get(key, NULL())      
            if isinstance(element, NULL):
                continue
            elif isinstance(element, dict):
                Storage(element).delete(value) if isinstance(value, dict) else self.root.update({key: NULL()})
            else:
                self.root.update({key: NULL()})
        self._clear_null()
        
    def _clear_null(self):
        '''Удаляем все NULL значения. проход только по верхнему уровню!'''
        for key, value in list(self.root.items()):
            if isinstance(value, NULL):
                self.root.pop(key)
    
    def __repr__(self):
        return f'Storage({self.root})'
    
    def asdict(self):
        return self.root

class StorageVar:
    def __init__(self, path: str | list[str] | dict):
        """
        path - указываем место нахожения переменной.
        Ссылаеться на одно атомарное значение
        """
        if isinstance(path, str):
            path = path.split('/')
        elif isinstance(path, dict):
            path = self.path_from_dict(path)
        self.path = path 

    def path_from_dict(self, path: dict):
        result = []
        current = path
        while isinstance(current, dict):
            key, value = next(current.items())
            result.append(str(key))
            current = value
        return result            
    
    def get_query(self, value=None):
        result = value
        for key in reversed(self.path):
            result = {key: result}
        return result

    def __set_name__(self, owner, name):
        self.name = name
    
    def __get__(self, instance, owner):
        result = instance.storage.get(self.get_query(None))
        for key in self.path:
            value = result.get(key, None)
            if value is None:
                return None
            result = value
        return result
        
    def __set__(self, instance, value):
        return instance.storage.set(self.get_query(value))
    
    def __delete__(self, instance):
        return instance.storage.delete(self.get_query(None))
