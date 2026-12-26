from queue import Queue
from time import perf_counter
from weakref import ref

class Task:
    def __init__(self, handler: callable):
        self.handler = handler
    
    def __call__(self, *args, **kwds):
        self.handler()

class TaskManager:
    def __init__(self):
        self.timer = None
        self.queue = Queue()
        self.next = Queue()
        
    def process(self, timeout=None):
        if timeout is not None:
            return self._process_with_timeout(timeout)
            
        while not self.queue.empty():
            task = self.queue.get()
            state = task()
            if state:
                self.next.put(task)
        self._swap()
        
    def _swap(self):
        self.queue, self.next = self.next, self.queue
    
    def _process_with_timeout(self, timeout: float):
        start = perf_counter()
        while not self.queue.empty():
            task = self.queue.get()
            state = task()
            if state:
                self.next.put(task)
            if (perf_counter() - start) > timeout:
                return
        self._swap()
    