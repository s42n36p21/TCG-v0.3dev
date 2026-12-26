from queue import PriorityQueue

class EventBus:
    """Шина событий"""
    
    def __init__(self):
        self._handlers: dict[int, list[tuple[int, callable]]] = dict()
        self._queue: PriorityQueue['Event'] = PriorityQueue()
    
    def on(self, event_type: 'EventType', order=0):
        """Подписаться на прослушивание события"""
        handlers = self._handlers.get(event_type.ID)
        if handlers is None:
            self._handlers[event_type.ID] = handlers = []
        
        def sub(handler):
            nonlocal handlers, order
            handlers.append((order, handler))
            handlers.sort(key=lambda t: t[0])
            return handler
        return sub
    
    def off(self, event_type: 'EventType', handler):
        """Отписаться от прослушивания события"""
        handlers = self._handlers.get(event_type.ID)
        if handlers is None:
            return
        
        for index, (order, handler) in enumerate(handlers):
            if handler == handlers:
                handlers.pop(index)
                return
        
    def emit(self, event: 'Event'):
        """Добавить событие"""
        self._queue.put(event)
        
    def update(self):
        """Запустить уведомление о событиях"""
        while not self._queue.empty():
            event = self._queue.get()
            for event_type in event.query_pipeline():
                self.handle(event_type, event)

    def handle(self, event_type: int, event: 'Event'):
        handlers = self._handlers.get(event_type)
        if handlers is None:
            return
        for ord, handler in handlers:
            handler(event)
            if event.handled:
                return
        
    def __call__(self, event: 'Event'):
        for event_type in event.query_pipeline():
            self.handle(event_type, event)
        
class EventType:
    """Тип события"""
    parent: 'EventType' = None
    ID = 0
    def __init__(self, name: str = None, parent=None):
        self.parent = parent
        self.ID = self._get_id()
        self.name = name or f'event#{self.ID}'
    
    @classmethod
    def _get_id(cls):
        new_id = cls.ID
        cls.ID += 1
        return new_id
    
    def __hash__(self):
        return hash(self.ID)
    
    def __eq__(self, value: 'EventType'):
        return self.ID == value.ID
    
class Event:
    """Событие"""
    event_type: EventType
    priority: int = 0
    handled: bool = False
    
    def __init__(self,
        event_type: EventType,
        priority: int = 0,
        ):
        self.event_type = event_type
        self.priority = priority 
        self.handled = False
    
    def __lt__(self, other: 'Event'):
        return self.priority < other.priority
    
    def query_pipeline(self):
        current = self.event_type
        pipeline: list[int] = []
        while current is not None:
            pipeline.append(current.ID)
            current = current.parent
        return pipeline
    
class Invoker:
    """Посредник"""

    
