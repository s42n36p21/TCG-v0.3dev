from uuid import uuid4, UUID
from pyglet.event import EventDispatcher
from .App import App
from .tools.logger import core_log, get_exception_msg
from .other_storage import Storage
from collections import deque

class MasterProxy:
    def __set_name__(self, owner, name):
        self._name = name
    
    def __get__(self, instance, owner):
        return getattr(instance.master, self._name)
    
    def __set__(self, instance, value):
        setattr(isinstance.master, self._name, value)

class Scene(EventDispatcher):
    """Класс для сцены уровня"""
    ID: UUID
    master: 'Scene'

    storage: Storage = MasterProxy()

    def __init__(self, master):
        self.master = master
        self.ID = uuid4()
        self.units: deque['Unit'] = deque()
        self.tasks: deque[callable] = deque()
        # self.systems = list()

        core_log.info(f"Создание сцены. Родительская сцена: {master}. ID: {self.ID}")
        core_log.info(f"Пытаемся загрузить сцену {self.ID}")
        try:
            self.setup()
        except Exception as er:
            mr, tr = get_exception_msg(er)
            core_log.error(f'Не удалось загрузить сцену {self.ID} по причине """\n{mr}\n"""')
            core_log.debug(tr)
            return
        core_log.info(f"Завершение создание сцены {self.ID}")
    
    def add(self, unit: 'Unit', left=False):
        if left:
            self.units.appendleft(unit)
        else:
            self.units.append(unit)
            
    def switch(self, scene_id: UUID):
        """Переключиться на другую сцену"""
    
    def boot(self):
        """Предстартовая загрузка, 
        должна быть асинхронная,
        чтобы не стопарить процесс"""
        yield
    
    def setup(self):
        """Выполняеться при создании сцены"""
    
    def start(self):
        """Выполняеться после завершения загрузки"""

    def destroy(self):
        """Уничтожение сцены"""
        for u in self.units:
            u.delete()
            
    def update(self, dt):
        """Главная итерация обновления"""
        for u in self.units:
            u.update(dt)
            
        for _ in range(len(self.tasks)):
            self.tasks.popleft()()
    
    def coroutine(self, gen):
        self.tasks.append(CoroutineAdapter(gen(), self.tasks))
    
class Unit:
    """Объекты и системы на сцене"""
    def update(self, dt):
        return
    
    def delete(self):
        return

class UnitAdapter(Unit):
    def __init__(self, inner, update=True, delete=True):
        self.inner = inner
        if not update:
            self.update = lambda dt: None
        if not delete:
            self.delete = lambda : None

    def update(self, dt):
        return self.inner.update(dt)
    
    def delete(self):
        return self.inner.delete()

class CoroutineAdapter:
    def __init__(self, generator, queue):
        self.generator = iter(generator)
        self.queue = queue
        
    def __call__(self, *args, **kwds):
        try:
            next(self.generator)
            self.queue.append(self)
        except StopIteration:
            pass

event_types = [
    'scene_setup',
    'scene_init',
    'scene_destroy',
    'scene_update',
]

for event_type in event_types:
    Scene.register_event_type(f'on_{event_type}')