from dataclasses import dataclass, field
from math import sin, pi
from typing import Any, Iterable, Protocol
from collections import OrderedDict
from abc import ABC
from functools import wraps

class Easing:
    """Класс с различными функциями интерполяции"""
    
    @staticmethod
    def begin(t: float) -> float:
        """Линейная интерполяция"""
        return 0
    
    @staticmethod
    def end(t: float) -> float:
        """Линейная интерполяция"""
        return 1
    
    @staticmethod
    def linear(t: float) -> float:
        """Линейная интерполяция"""
        return t
    
    @staticmethod
    def ease_in_quad(t: float) -> float:
        """Квадратичное ускорение"""
        return t * t
    
    @staticmethod
    def ease_out_quad(t: float) -> float:
        """Квадратичное замедление"""
        return t * (2 - t)
    
    @staticmethod
    def ease_in_out_quad(t: float) -> float:
        """Квадратичное ускорение и замедление"""
        return 2 * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 2) / 2
    
    @staticmethod
    def ease_in_cubic(t: float) -> float:
        """Кубическое ускорение"""
        return t * t * t
    
    @staticmethod
    def ease_out_cubic(t: float) -> float:
        """Кубическое замедление"""
        return 1 - pow(1 - t, 3)
    
    @staticmethod
    def ease_in_out_cubic(t: float) -> float:
        """Кубическое ускорение и замедление"""
        return 4 * t * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2
    
    @staticmethod
    def ease_in_out_sin(t: float) -> float:
        """Синусойдная"""
        return (sin((t-0.25)*2*pi) + 1) / 2

    @staticmethod
    def const(value: float) -> float:
        """Фиксированное значение"""
        def wrapper(t: float):
            return value
        return wrapper
    
    @staticmethod
    def reverse(ease: callable):
        def wrapper(t: float):
            return ease(1 - t)
        return wrapper
    
    @staticmethod
    def flip(ease: callable):
        def wrapper(t: float):
            return 1 - ease(t)
        return wrapper
    
    @staticmethod
    def reverse_flip(ease: callable):
        def wrapper(t: float):
            return 1 - ease(1 - t)
        return wrapper
    
    @staticmethod
    def mix(*eases: callable, key=lambda a: sum(a) / len(a)):
        def wrapper(t: float):
            return key([e(t) for e in eases])
        return wrapper
    
    @staticmethod
    def merge():
        pass
    
    @staticmethod
    def fract(ease: callable):
        def wrapper(t: float):
            return ease(t) % 1
        return wrapper 
    
    @staticmethod
    def clamp(ease: callable):
        def wrapper(t: float):
            return min(max(ease(t), 0), 1)
        return wrapper 
    
    @staticmethod
    def localize(ease: callable, begin: float, end: float):
        def wrapper(t: float):
            return ease((t - begin) / (end - begin))
        return wrapper
    
    @staticmethod
    def globalize(ease: callable, begin: float, end: float):
        def wrapper(t: float):
            return (ease(t) - begin) / (end - begin)
        return wrapper
    
class CombinedEasing:
    easing_func: list['Animation']
    spans: list[float]
    
    def __init__(self, *args):
        is_easing = True
        self.easing_func = list()
        self.spans = list()
        
        for arg in args:
            if is_easing:
                self.easing_func.append(arg)
            else:
                self.spans.append(arg)
            is_easing = not is_easing
        self.spans.append(1)
        
    def __call__(self, t: float):
        spans = iter(self.spans)
        begin = 0
        end = next(spans)
        func_index = 0
        
        for right in spans:
            if t < end:
                break
            else:
                func_index += 1
                begin, end = end, right
                
        return self.easing_func[func_index](self.remap(t, begin, end, 0, 1))

    @staticmethod
    def remap(value: float, in_min: float, in_max: float, out_min: float, out_max: float) -> float:
        return (value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

def remap(value: float, in_min: float, in_max: float, out_min: float, out_max: float) -> float:
    (value - in_min) / (in_max - in_min)
    (value) * (out_max - out_min) + out_min
    #(start + (end - start) * t)

class AnimationSetter(Protocol):
    def __call__(self, value):
        """Передаеться текущее значение из аниматора"""

class Animation:
    start_value: Any
    end_value: Any
    duration: float
    ease = Easing.linear
    setter: AnimationSetter = None
    reverse: bool = False
    loop: bool = False
    exit_value: list[float] = [0, 1]
    progress: float = 0
    
    is_done: bool = False
    is_pause: bool = False
    
    
    def __init__(self, 
                 start_value: Any,
                 end_value: Any,
                 duration: float,
                 setter: AnimationSetter = None,
                 ease = Easing.linear,
                 progress: float = 0,
                 reverse: bool = False,
                 loop: bool = False,
                 exit_value: list[float] = [0, 1]
                ):
        self.start_value = start_value
        self.end_value = end_value
        self.duration = duration
        self.ease = ease
        self.setter = setter
        self.progress = progress
        self.reverse = reverse
        self.loop = loop
        self.exit_value = exit_value
    
    @staticmethod
    def lerp(start, end, t):
        if isinstance(start, Iterable):
            return type(start)([Animation.lerp(start_obj, end_obj, t) for start_obj, end_obj in zip(start, end)])
        return type(start)(start + (end - start) * t)

    def update(self, dt):
        if self.is_done:
            return True
        
        if self.is_pause:
            return
        
        self.progress += -dt/self.duration if self.reverse else dt/self.duration
        if self.loop:
            self.progress %= 1
        else:
            self.progress = max(min(self.progress, 1), 0)
            self.is_done = self.progress in self.exit_value
                 
        
        if self.setter is not None:
            self.setter(self.lerp(self.start_value, self.end_value, self.ease(self.progress)))

        return self.is_done

    def done(self):
        self.is_pause = False
        self.is_done = True
        
    def pause(self):
        self.is_pause = True
        
    def resume(self):
        self.is_pause = False
    
    def speed_up(self, scale: float):
        self.duration *= 1/scale
    
    def undo(self):
        self.reverse = not self.reverse

    
class CombinedAnimatrion(ABC):
    animations: OrderedDict[int, list[Animation]]
    
    def __init__(self):
        self.animations = OrderedDict()
    
    def update(self, dt):
        pass
    
    def done(self):
        for anim_queue in self.animations.values():
            for anim in anim_queue:
                anim.done()
        
    def pause(self):
        for anim_queue in self.animations.values():
            for anim in anim_queue:
                anim.pause()
        
    def resume(self):
        self.is_pause = False
    
    def speed_up(self, scale: float):
        self.duration *= 1/scale
    
    def undo(self):
        self.reverse = not self.reverse
    
    def process(self, queue, dt):
        pass
    
    def animate(self, animation: Animation, priority: int=0):
        pass
    
    
    
class ParallelAnimation:
    pass
 
class SequenceAnimation:
    pass
        
    
class Animator:
    animations: OrderedDict[int, list[Animation]]
    
    def __init__(self):
        self.animations = OrderedDict()
    
    def update(self, dt):
        for animations in self.animations.values():
            self.process(animations, dt)

    def process(self, queue, dt):
        done = []
        
        for index, animation in enumerate(queue):
            if animation.update(dt):
                done.append(index)
                
        for index in reversed(done):
            queue.pop(index)

    def animate(self, animation: Animation, priority: int=0):
        section = self.animations.get(priority, None)
        if section is None:
            self.animations[priority] = [animation]
            self.animations = OrderedDict(sorted(list(self.animations.items())))
        else:
            section.append(animation)

if __name__ == "__main__":
    # for i in range(101):
    #     print(Animation.lerp([255,[0,0]], [0,[255,255]], i/100))
    e = lambda t: t
    CombinedEasing(e,0.1,e,.2,e,.3,e)(.04)
    

class FakeAnimator(Animator):
    def animate(self, animation: Animation, priority: int=0):
        return