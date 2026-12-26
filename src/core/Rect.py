from dataclasses import dataclass
from pyglet.math import Vec2
from enum import Enum
from typing import Tuple, TypeAlias, Any

HORIZONTAL = Vec2(1, 0)
VERTICAL = Vec2(0, 1)

class Axis(Enum):
    BOTTOM = -VERTICAL
    TOP = VERTICAL
    LEFT = -HORIZONTAL
    RIGHT = HORIZONTAL
    MID = Vec2(0, 0)
 
class Anchor(Enum):
    TOP_LEFT = Axis.LEFT.value + Axis.TOP.value
    TOP_RIGHT = Axis.RIGHT.value + Axis.TOP.value
    BOTTOM_LEFT = Axis.LEFT.value + Axis.BOTTOM.value
    BOTTOM_RIGHT = Axis.RIGHT.value + Axis.BOTTOM.value
    MID_LEFT = Axis.MID.value + Axis.LEFT.value
    MID_RIGHT = Axis.MID.value + Axis.RIGHT.value
    MID_TOP = Axis.MID.value + Axis.TOP.value
    MID_BOTTOM = Axis.MID.value + Axis.BOTTOM.value
    CENTER = Axis.MID.value + Axis.MID.value

Point = Tuple[float, float]
Side: TypeAlias = float

@dataclass
class Rect:
    x: float = 0
    y: float = 0
    width: float = 0
    height: float = 0

    @classmethod
    def from_points(cls, start_point: Point = (0, 0), end_point: Point = (0, 0)) -> 'Rect':
        """Построить прямоугольник по двум точкам"""
        return cls(
            min(start_point[0], end_point[0]),
            min(start_point[1], end_point[1]),
            abs(start_point[0] - end_point[0]),
            abs(start_point[1] - end_point[1])            
        )

    @classmethod
    def from_sides(cls, top: Side = 0, right: Side = 0, bottom: Side = 0, left: Side = 0) -> 'Rect':
        """Построить прямоугольник по координатам его сторон"""
        return cls.from_points((left, bottom), (right, top))
    
    @classmethod
    def from_pos_size(cls, position: Point=(0, 0), size: Tuple[0, 0]=(0, 0)) -> 'Rect':
        """Построить прямоугольник по позиции и размеру"""
        return cls(*position, *size)
    
    @classmethod
    def from_rect(cls, rect: 'Rect') -> 'Rect':
        """Построить прямоугольник по позиции и размеру"""
        return cls(*rect)

    def __iter__(self):
        return iter((self.x, self.y, self.width, self.height))
    
    def edit(self, obj):
        obj.position = self.position
        obj.width = self.width
        obj.height = self.height

    def sides(self) -> dict[str, float]:
        """Получить словарь сторон"""
        return dict(
            top=self.top, 
            right=self.right, 
            bottom=self.bottom, 
            left=self.left
        )
    
    def copy(self) -> 'Rect':
        """Получить копию прямоугольника"""
        return Rect(*self)
    
    def __getitem__(self, key: str):
        return getattr(self, key)
    
    def normalize(self) -> 'Rect':
        """Нормализует прямоугольник, чтобы его размер был положительным"""
        if self.width < 0:
            self.x += self.width
        if self.height < 0:
            self.y += self.height
        self.width, self.height = map(abs, (self.width, self.height))
        return self
    
    def __contains__(self, other: 'Rect'):
        return self.contain(other)
        
    def __and__(self, other: 'Rect'):
        return self.clip(other)

    def __or__(self, other: 'Rect') -> 'Rect':
        return self.union(other)
    
    def contain(self, other: 'Rect') -> bool:
        """Проверка на то, содержит ли прямоугольник указанный объект"""
        if isinstance(other, Rect):
            return self.left <= other.left and self.bottom <= other.bottom and \
                self.right >= other.right and self.top >= other.top
        
        return (self.left <= other[0] <= self.right) and \
                (self.bottom <= other[1] <= self.top)
    
    def clip(self, other: "Rect") -> 'Rect':
        """Возвращает прямоугольник пересечения (общую область)"""
        left = max(self.left, other.left)
        right = min(self.right, other.right)
        bottom = max(self.bottom, other.bottom)
        top = min(self.top, other.top)
        
        if left > right or bottom > top:
            return None
            
        return Rect.from_sides(top, right, bottom, left)
    
    def union(self, other: 'Rect') -> 'Rect':
        """Возвращает прямоугольник, охватывающий оба прямоугольника"""
        left = min(self.left, other.left)
        right = max(self.right, other.right)
        bottom = min(self.bottom, other.bottom)
        top = max(self.top, other.top)
        
        return Rect.from_sides(top, right, bottom, left)
    
    def collide(self, other: 'Rect') -> bool:
        """Проверка на пересечение прямоугольников"""
        left = max(self.left, other.left)
        right = min(self.right, other.right)
        bottom = max(self.bottom, other.bottom)
        top = min(self.top, other.top)
        
        return not (left > right or bottom > top)
    
    @property
    def w(self) -> float:
        return self.width

    @w.setter
    def w(self, new: float): 
        self.width= new
    
    @property
    def h(self) -> float:
        return self.height

    @h.setter
    def h(self, new: float): 
        self.height = new

    @property
    def position(self) -> Vec2:
        return Vec2(self.x, self.y)

    @position.setter
    def position(self, new: Vec2): 
        self.x, self.y = new

    @property
    def size(self) -> Vec2:
        return Vec2(self.w, self.h)

    @size.setter
    def size(self, new: Vec2): 
        self.width, self.height = new

    @property
    def top(self) -> float:
        return self.y + self.h

    @property
    def right(self) -> float:
        return self.x + self.w
    
    @property
    def bottom(self) -> float:
        return self.y

    @property
    def left(self) -> float:
        return self.x

    @top.setter
    def top(self, new: float):
        self.height = new - self.y

    @right.setter
    def right(self, new: float):
        self.width = new - self.x
    
    @bottom.setter
    def bottom(self, new: float):
        self.height -= new - self.y
        self.y = new

    @left.setter
    def left(self, new: float):
        self.width -= new - self.x
        self.x = new

    t, r, b, l = top, right, bottom, left

    def point(self, anchor: Anchor | str):
        """Получить точку в прямоугольике через якорь"""
        (anchor.value + 1) / 2 * self.size + self.position





    
