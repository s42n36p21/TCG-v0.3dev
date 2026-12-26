from time import perf_counter
from typing import Any

class Timer:
    start_time: float = 0
    allocated_time: float = 0
    counter: Any
    pause_time: float = 0

    def __init__(self, counter=perf_counter):
        """counter - источник текущего времени"""
        self.counter = counter

    def now(self) -> float:
        return self.pause_time or self.counter()

    def allocate(self, time):
        self.allocated_time = time

    def schedule(self, end_time):
        self.allocated_time = end_time - self.counter()

    def start(self):
        self.start_time = self.counter()
        self.pause_time = 0

    def pause(self):
        self.pause_time = self.now()

    def resume(self):
        self.start_time += self.counter() - self.pause_time
        self.pause_time = 0

    def tick(self):
        return self.remained() < 0

    def remained(self):
        return self.allocated_time - self.passed()

    def passed(self):
        return self.now() - self.start_time

    def append(self, time: float):
        self.allocated_time += time

    def remove(self, time: float):
        self.allocated_time -= time

    def __bool__(self):
        return self.tick()
    
    def __enter__(self):
        self.start()

    def __exit__(self, exc_type, exc, tb):
        self.pause()
