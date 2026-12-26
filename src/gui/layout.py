from dataclasses import dataclass, field
from enum import auto, Enum
from pyglet.graphics import Batch
from pyglet.shapes import Rectangle
from pyglet.text import Label
from typing import Any, Protocol



from core.tools.common import trc

class SizingValueType(Enum):
    FIXED = auto()  
    RELATIVE = auto()
    FIT = auto()
    SHRINK = auto()
    GROW = auto()
    
    def resizeable(self):
        return self not in {SizingValueType.FIXED, SizingValueType.RELATIVE} 
    
    def growable(self):
        return self in (SizingValueType.SHRINK, SizingValueType.GROW)

@dataclass
class SizingValue():
    value: float = 0
    type: SizingValueType = SizingValueType.SHRINK 
    fract: float = 1
    min: float = 0
    max: float = float('inf')
    
    def __post_init__(self):
        self.value = min(max(self.value, self.min), self.max)
        if self.type == SizingValueType.FIXED:
            self.min = self.value
    
    def resize(self, value: float):
        self.value = min(max(value, self.min), self.max)
        return value - self.value
    
    def limit_min(self, value: float):
        self.min = max(value, self.min)
        self.resize(self.value)
        
    def limit_max(self, value: float):
        self.max = min(value, self.max)
        self.resize(self.value)
    
@dataclass
class Sizing:
    width: SizingValue = field(default_factory=SizingValue)
    height: SizingValue = field(default_factory=SizingValue)

    def __getitem__(self, key):
        if key == Axis.HORIZONTAL:
            return self.width
        else:
            return self.height
    
@dataclass
class Gap:
    top: float = 0
    right: float = 0
    bottom: float = 0
    left: float = 0
    
    def __init__(self, top: float = None, right: float = None,
                 bottom: float = None, left: float = None,
                 horizontal: float= None, vertical: float=None,
                 all: float=0):
        self.top = (all if vertical is None else vertical) if top is None else top
        self.right = (all if horizontal is None else horizontal) if right is None else right
        self.bottom = (all if vertical is None else vertical) if bottom is None else bottom
        self.left = (all if horizontal is None else horizontal) if left is None else left
    
    @property
    def width(self):
        return self.left + self.right
    
    @property
    def height(self):
        return self.top + self.bottom
    
    def __getitem__(self, key):
        if key == Axis.HORIZONTAL:
            return self.width
        else:
            return self.height

    def direction_gap(self, axis: 'Axis', inv=False):
        if axis == Axis.HORIZONTAL:
            return self.right if inv else self.left 
        else:
            return self.top if inv else self.bottom
        
    @classmethod
    def css_notation(cls, *args):
        if not 1 <= len(args) <= 4:
            raise ValueError("CSS notation requires 1 to 4 arguments")

        if len(args) == 1:
            return cls(all=args[0])
        elif len(args) == 2:
            return cls(vertical=args[0], horizontal=args[1])
        elif len(args) == 3:
            return cls(top=args[0], horizontal=args[1], bottom=args[2])
        else:
            return cls(top=args[0], right=args[1], bottom=args[2], left=args[3])

class Axis(Enum):
    HORIZONTAL = False
    VERTICAL = True

    def normal(self):
        if self == Axis.HORIZONTAL:
            return Axis.VERTICAL
        return Axis.HORIZONTAL

class PositionValueType(Enum):
    STATIC = auto()
    ABSOLUTE = auto()
    RELATIVE = auto()

@dataclass
class PositionValue():
    value: float = 0
    type: PositionValueType = PositionValueType.STATIC
    
    @classmethod
    def center(cls):
        return cls(0.5, PositionValueType.RELATIVE)
    
    @classmethod
    def start(cls):
        return cls(0.0, PositionValueType.RELATIVE)
    
    @classmethod
    def end(cls):
        return cls(1.0, PositionValueType.RELATIVE)

@dataclass
class Position:
    x: PositionValue = field(default_factory=PositionValue)
    y: PositionValue = field(default_factory=PositionValue)
    
    def __getitem__(self, key):
        if key == Axis.HORIZONTAL:
            return self.x
        else:
            return self.y

AnchorValueType = PositionValueType

@dataclass
class AnchorValue():
    value: float = 0
    type: PositionValueType = PositionValueType.STATIC
    
    @classmethod
    def center(cls):
        return cls(0.5, PositionValueType.RELATIVE)
    
    @classmethod
    def start(cls):
        return cls(0.0, PositionValueType.RELATIVE)
    
    @classmethod
    def end(cls):
        return cls(1.0, PositionValueType.RELATIVE)

@dataclass
class Anchor:
    x: AnchorValue = field(default_factory=AnchorValue)
    y: AnchorValue = field(default_factory=AnchorValue)
    
    def __getitem__(self, key):
        if key == Axis.HORIZONTAL:
            return self.x
        else:
            return self.y
@dataclass
class GridCellPlace:
    start: int = None
    end: int = None
    span: int = 1
    
    def __init__(self, start=None, end=None, span=1):
        if (start is not None):
            if (end is not None):
                span = end - start
            else:
                end = start + span

        self.start = start
        self.end = end
        self.span = span

        
@dataclass
class GridPlace:
    row: GridCellPlace = field(default_factory=GridCellPlace)
    column: GridCellPlace = field(default_factory=GridCellPlace)
    name: str = None
       
    def __getitem__(self, key):
        if key == Axis.HORIZONTAL:
            return self.column
        else:
            return self.row    

@dataclass
class BoxModel:
    sizing: Sizing = field(default_factory=Sizing)
    padding: Gap = field(default_factory=Gap)
    margin: Gap = field(default_factory=Gap)
    position: Position = field(default_factory=Position)
    anchor: Anchor = field(default_factory=Anchor)
    grid_place: GridPlace = field(default_factory=GridPlace)
    
    def is_span(self, axis):
        return self.span[axis] != 1
    
    @property
    def outer_width(self):
        return self.sizing.width.value + self.margin.width
    
    @property
    def inner_width(self):
        return self.sizing.width.value - self.padding.width
    
    @property
    def outer_height(self):
        return self.sizing.height.value + self.margin.height
    
    @property
    def inner_height(self):
        return self.sizing.height.value - self.padding.height
    
    def inner(self, axis: Axis):
        if axis == Axis.HORIZONTAL:
            return self.inner_width
        else:
            return self.inner_height
        
    def outer(self, axis: Axis):
        if axis == Axis.HORIZONTAL:
            return self.outer_width
        else:
            return self.outer_height
        
    def rect(self):
        return (self.position.x.value, self.position.y.value, self.sizing.width.value, self.sizing.height.value)
    
    
@dataclass
class BaseLayout:
    parent: 'BaseLayout' = None
    children: list['BaseLayout'] = field(default_factory=list)
    box: BoxModel = field(default_factory=BoxModel)
    id: str = None
    
    def __hash__(self):
        return hash(id(self))
    
    def __eq__(self, value):
        return id(self) == id(self)
    
    def fit(self, axis: Axis):
        """Подстраиваем контейнер под содержимое на данной оси"""
        
    def grow_and_shrink(self, axis: Axis):
        """Растим или сжимаем содержимое""" 
    
    def positions_and_aligment(self):
        """Позиционируем (с выравниванием) элементы"""
        
    def fit_children(self, axis: Axis):
        for child in self.children:
            child.fit(axis)
        
    def grow_and_shrink_children(self, axis: Axis):
        for child in self.children:
            child.grow_and_shrink(axis)
    
    def positions_and_aligment_children(self):
        for child in self.children:
            child.positions_and_aligment()
    
    def max_outer_size(self, axis: Axis):
        """Необходимая ширина для контейнера"""
        if not self.children:
            return 0
        return max([child.box.outer(axis) for child in self.children])
    
    def max_outer_min_size(self, axis: Axis):
        """Необходимая ширина для контейнера"""
        if not self.children:
            return 0
        return max([child.box.sizing[axis].min + child.box.margin[axis] for child in self.children])
    
    
    def sum_outer_size(self, axis: Axis):
        """Необходимая ширина для контейнера"""
        if not self.children:
            return 0
        return sum([child.box.outer(axis) for child in self.children])
    
    def sum_outer_min_size(self, axis: Axis):
        """Необходимая ширина для контейнера"""
        if not self.children:
            return 0
        return sum([child.box.sizing[axis].min + child.box.margin[axis] for child in self.children])
    
    
    def group_by_grow(self, axis: Axis):
        """Разбиваем детей на две группы, первая может растягиваться и сжиматься, а вторая нет"""
        growable: list[BaseLayout] = []
        ungrowable: list[BaseLayout] = []
        
        for child in self.children:
            if child.box.sizing[axis].type.growable():
                growable.append(child)
            else:
                ungrowable.append(child)
        
        return growable, ungrowable
    
    def fix_relative_children(self, axis: Axis):
        """Устанавливаем итоговые размеры элементам, зависющие от них"""
        size = (self.box.sizing[axis].value - self.box.padding[axis])
        for child in self.children:
            if child.box.sizing[axis].type == SizingValueType.RELATIVE:
                child_size = child.box.sizing[axis]
                child_size.resize(child_size.fract * size - child.box.margin[axis])
    
    def fix_shrink_children(self, axis: Axis):
        for child in self.children:
            if child.box.sizing[axis].type == SizingValueType.SHRINK:
                child_size = child.box.sizing[axis].value
                child.box.sizing[axis].limit_max(child_size)

    def push(self, *layouts: 'BaseLayout'):
        for child in layouts:
            self.children.append(child)
            child.parent = self
    
    def render(self):
        self.fit(Axis.HORIZONTAL)
        #print(self.box, '\n')
        self.grow_and_shrink(Axis.HORIZONTAL)
        #print(self.box, '\n')
        self.fit(Axis.VERTICAL)
        #print(self.box, '\n')
        self.grow_and_shrink(Axis.VERTICAL)
        #print(self.box, '\n')
        self.positions_and_aligment()
        #print(self.box, '\n')

    def debug(self):
        return self.id if self.id is not None else id(self)
    
class PositionLayout(BaseLayout):
    def fit(self, axis: Axis):
        """Подстраиваем контейнер под содержимое на данной оси"""
        self.fit_children(axis)
        
        if not self.box.sizing[axis].type.resizeable():
            return
        
        self.box.sizing[axis].resize(self.max_outer_size(axis) + self.box.padding[axis])

    def grow_and_shrink(self, axis: Axis):
        """Растим или сжимаем содержимое""" 
        growable, ungrowable = self.group_by_grow(axis)
        
        self.fix_relative_children(axis)   
        self.fix_shrink_children(axis) 
        
        for child in growable:
            child.box.sizing[axis].resize(self.box.inner(axis) - child.box.margin[axis])
        
        self.grow_and_shrink_children(axis)
        
    def positions_and_aligment(self):
        """Позиционируем (с выравниванием) элементы"""
        for axis in [Axis.HORIZONTAL, Axis.VERTICAL]:
            size = self.box.inner(axis)
            position = self.box.position[axis].value + self.box.padding.direction_gap(axis)
            for child in self.children:
                child_position = child.box.position[axis]
                match child_position.type:
                    case PositionValueType.RELATIVE:
                        child_position.value = child_position.value * size + position + child.box.margin.direction_gap(axis)
                    case PositionValueType.STATIC:
                        child_position.value += position + child.box.margin.direction_gap(axis)
                    case PositionValueType.ABSOLUTE:
                        child_position.value = child_position.value + child.box.margin.direction_gap(axis)
                
                child_anchor = child.box.anchor[axis]
                match child_anchor.type:
                    case PositionValueType.RELATIVE:
                        child_position.value -= child_anchor.value * child.box.outer(axis)
                    case PositionValueType.ABSOLUTE:
                        child_position.value -= child_anchor.value
                    
        self.positions_and_aligment_children()
        
    def __hash__(self):
        return hash(id(self))
    
    def __eq__(self, value):
        return id(self) == id(self)

class Justify(Enum):
    START = auto()
    END = auto()
    CENTER = auto()
    BETWEEN = auto()
    AROUND = auto()
    EVENLY = auto()
 
class Align(Enum):
    START = auto()
    END = auto()
    CENTER = auto()
    BETWEEN = auto()
    AROUND = auto()

@dataclass
class FlexLayout(BaseLayout):
    axis: Axis = Axis.VERTICAL
    justify: Justify = Justify.START
    align: Align = Align.START
    reversed: bool = False
    
    def fit(self, axis: Axis):
        """Подстраиваем контейнер под содержимое на данной оси"""
        self.fit_children(axis)
        
        if not self.box.sizing[axis].type.resizeable():
            return
        
        if axis.normal() == self.axis:
            self.box.sizing[axis].resize(self.max_outer_size(axis) + self.box.padding[axis])
            self.box.sizing[axis].limit_min(self.max_outer_min_size(axis) + self.box.padding[axis])
        else:
            self.box.sizing[axis].resize(self.sum_outer_size(axis) + self.box.padding[axis])
            self.box.sizing[axis].limit_min(self.sum_outer_min_size(axis) + self.box.padding[axis])
    
    def grow_and_shrink(self, axis: Axis):
        """Растим или сжимаем содержимое""" 
        growable, ungrowable = self.group_by_grow(axis)
        
        self.fix_relative_children(axis)    
        self.fix_shrink_children(axis)
        
        if axis.normal() == self.axis:
            for child in growable:
                child.box.sizing[axis].resize(self.box.inner(axis) - child.box.margin[axis])
        else:
            while True:    
                remaining = self.box.inner(axis) - sum([
                    child.box.outer(axis) for child in ungrowable]) - sum([
                    child.box.margin[axis] for child in growable
                ])
                
                if not ((abs(remaining) > 1e-10) and (growable)):
                    break
                
                done: list[int] = []
                fract_sum = sum([child.box.sizing.width.fract for child in growable])
                for index, child in enumerate(growable):
                    fract = child.box.sizing[axis].fract
                    if abs(child.box.sizing[axis].resize(fract / fract_sum * remaining)) > 1e-10:
                        done.append(index)
                        ungrowable.append(child)
                
                for index in reversed(done):
                    growable.pop(index)
                
                remaining = self.box.inner(axis) - sum([
                    child.box.outer(axis) for child in ungrowable]) - sum([
                    child.box.outer(axis) for child in growable
                ])
                
                if not ((abs(remaining) > 1e-10) and (growable)):
                    break
        
        self.grow_and_shrink_children(axis)
    
    def positions_and_aligment(self):
        """Позиционируем (с выравниванием) элементы"""
        reversing_list = self.reversed
        if self.axis == Axis.VERTICAL:
            reversing_list = not reversing_list
        
        if reversing_list:
            self.children.reverse()
        
        for axis in [Axis.HORIZONTAL, Axis.VERTICAL]:
            if axis.normal() == self.axis:
                position = self.box.position[axis].value + self.box.padding.direction_gap(axis)
                for child in self.children:
                    child.box.position[axis].value = position + child.box.margin.direction_gap(axis)
            else:
                current = self.box.position[axis].value + self.box.padding.direction_gap(axis)
                for child in self.children:
                    child.box.position[axis].value = current + child.box.margin.direction_gap(axis)
                    current += child.box.outer(axis)
        
        for axis in [Axis.HORIZONTAL, Axis.VERTICAL]:
            if axis.normal() == self.axis:
                remaining = self.box.inner(axis)
                match self.align:
                    case Align.START:
                        if self.axis == Axis.HORIZONTAL:
                            for child in self.children:
                                child.box.position[axis].value += remaining - child.box.outer(axis)
                    case Align.CENTER:
                        for child in self.children:
                            child.box.position[axis].value += remaining/2 - child.box.outer(axis)/2
                    case Align.END:
                        if self.axis == Axis.VERTICAL:
                            for child in self.children:
                                child.box.position[axis].value += remaining - child.box.outer(axis)
                    case Align.BETWEEN:
                        for child in self.children:
                            child.box.position[axis].value += remaining/2 - child.box.outer(axis)/2
                    case Align.AROUND:
                        for child in self.children:
                            child.box.position[axis].value += remaining/2 - child.box.outer(axis)/2
            else:
                remaining = self.box.inner(axis) - self.sum_outer_size(axis)
                match self.justify:
                    case Justify.START:
                        if self.axis == Axis.VERTICAL:
                            for child in self.children:
                                child.box.position[axis].value += remaining
                    case Justify.END:
                        if self.axis == Axis.HORIZONTAL:
                            for child in self.children:
                                child.box.position[axis].value += remaining
                    case Justify.CENTER:
                        for child in self.children:
                            child.box.position[axis].value += remaining/2
                    case Justify.BETWEEN:
                        try:
                            remaining /= len(self.children) - 1
                        except ZeroDivisionError:
                            remaining = 0
                        for index, child in enumerate(self.children):
                            child.box.position[axis].value += remaining * index
                    case Justify.AROUND:
                        try:
                            remaining /= len(self.children)
                        except ZeroDivisionError:
                            remaining = 0
                        for index, child in enumerate(self.children):
                            child.box.position[axis].value += remaining * index + remaining/2
                        
                    case Justify.EVENLY:
                        remaining /= len(self.children) + 1
                        for index, child in enumerate(self.children, start=1):
                            child.box.position[axis].value += remaining * index
                        
        if reversing_list:
            self.children.reverse()
        
        self.positions_and_aligment_children()
        
            
    def __hash__(self):
        return hash(id(self))
    
    def __eq__(self, value):
        return id(self) == id(self)

@dataclass
class GridLayout(BaseLayout):
    axis: Axis = Axis.VERTICAL
    row_template: list[SizingValue] = field(default_factory=list)
    column_template: list[SizingValue] = field(default_factory=list)
    area_template: str = None
    justify: Justify = Justify.START
    align: Align = Align.START
    
    @staticmethod
    def find_free_space(mat, x, y, width, height):
        range_y = list(range(len(mat)-height+1)) if y is None else [y]
        range_x = list(range(len(mat[0])-width+1)) if x is None else [x]
        
        for cy in range_y:
            for cx in range_x:
                free = True
                for i in range(cy, cy+height):
                    for j in range(cx, cx+width):
                        free = mat[i][j] is None
                        if not free:
                            break
                    if not free:
                        break
                if free:
                    return cx, cy
        return -1, -1

    def pack_child(self, mat, child: BaseLayout):
        if child.box.grid_place.name is not None:
            place: GridPlace = self.template_area_alias.get(child.box.grid_place.name)
            if place is not None:
                name = child.box.grid_place.name
                child.box.grid_place.column = place.column
                child.box.grid_place.row = place.row
                child.box.grid_place.name = name
                
        grid_place = child.box.grid_place
        x = grid_place.column.start
        y = grid_place.row.start
        width = grid_place.column.span
        height = grid_place.row.span
        
        x, y = GridLayout.find_free_space(mat, x, y, width, height)
        if (x, y) == (-1, -1):
            return
        
        grid_place.column.start = x
        grid_place.row.start = y
        
        row = [child for _ in range(width)]
        # print(x, y, width, height)
        for gap in range(height):
            mat[y+gap][x:x+width] = row
        
    def setup_template(self):
        col_size = len(self.column_template)
        row_size = len(self.row_template)
        
        grid_places = {}
        if self.area_template is not None:
            grid_places, (acolumn_size, arow_size) = self.template_area_parser(self.area_template)
            dcol_size = (acolumn_size - col_size)
            drow_size = (arow_size - row_size)
            if (dcol_size > 0):
                col_size += dcol_size
                self.column_template.extend([SizingValue() for _ in range(dcol_size)])
            if (drow_size > 0):
                row_size += drow_size
                self.row_template.extend([SizingValue() for _ in range(drow_size)])
        
        self.template_area_alias = grid_places
        mat = [[None for _ in range(col_size)] for _ in range(row_size)]
        
        def print_mat(mat):
            now = []
            for row in mat:
                for child in row:
                    if child is None:
                        print(None, end=' ')
                    else:
                        if child not in now:
                            now.append(child)
                        print(now.index(child), end=' ')
                print()

        
        def calc_priority(child: BaseLayout):
            column = child.box.grid_place.column
            row = child.box.grid_place.row
            name = child.box.grid_place.name
            priority = 0
            
            priority += 0 if column.start is None else 1 << 3
            priority += 0 if row.start is None else 1 << 3
            priority += 0 if column.span == 1 else 1 << 1
            priority += 0 if row.span == 1 else 1 << 1
            priority += 0 if name is None else 1 << 0
            
            return -priority
            
        children = sorted(self.children, key=calc_priority)
        for child in children:
            #print_mat(mat)
            self.pack_child(mat, child)
        #print_mat(mat)
        
        self.children.clear()
        for row in mat:
            for child in row:
                self.children.append(self.get_space() if child is None else child)
        #print_mat([self.children])
        
    def fit(self, axis):
        """Подстраиваем контейнер под содержимое на данной оси"""
        if axis == Axis.HORIZONTAL:
            self.setup_template()        
        
        self.fit_children(axis)
        
        template = self.get_template(axis)
        
        for index, child in enumerate(template):
            children = self.get_children_by_index(axis, index)
            if child.type.resizeable():
                child.resize(self.get_cell_min(axis, children))   
                child.limit_min(self.get_cell_min_min(axis, children))
        
        
            # self.box.sizing[axis].resize(self.max_outer_size(axis) + self.box.padding[axis])
            # self.box.sizing[axis].limit_min(self.max_outer_min_size(axis) + self.box.padding[axis])

        if not self.box.sizing[axis].type.resizeable():
            return
        
        self.box.sizing[axis].resize(self.get_sum_children(template) + self.box.padding[axis])
        self.box.sizing[axis].limit_min(self.get_sum_min_children(template) + self.box.padding[axis])

    def grow_and_shrink(self, axis):
        """Растим или сжимаем содержимое"""
        template = self.get_template(axis)    
        growable, ungrowable = self.group_by_grow_template(template)
        
        #print(template)
        
        self.fix_relative_children(axis)   
        self.fix_shrink_children(axis)
        self.fix_relative_template(axis, template)
        self.fix_shrink_template(axis, template)
        
        while True: 
            remaining = self.box.inner(axis) - sum([
                child.value for child in ungrowable])
            
            if not ((abs(remaining) > 1e-10) and (growable)):
                break
            
            done: list[int] = []
            fract_sum = sum([child.fract for child in growable])
            for index, child in enumerate(growable):
                fract = child.fract
                if abs(child.resize(fract / fract_sum * remaining)) > 1e-10:
                    done.append(index)
                    ungrowable.append(child)
            
            for index in reversed(done):
                growable.pop(index)

            remaining = self.box.inner(axis) - sum([
                child.value for child in ungrowable]) - sum([
                child.value for child in growable
            ]) 
            
            if not ((abs(remaining) > 1e-10) and (growable)):
                break
        
        prefix = [0] * (len(template) + 1)
        for index, template_child in enumerate(template):
            prefix[index + 1] = prefix[index] + template_child.value
        
        for index, template_child in enumerate(template):
            children = self.get_children_by_index(axis, index)
            for child in children:
                span = child.box.grid_place[axis]
                if child.box.sizing[axis].type.resizeable():
                    if child.box.grid_place[axis].span == 1:
                        child.box.sizing[axis].resize(template_child.value - child.box.margin[axis])
                    else:
                        child.box.sizing[axis].resize(prefix[span.start + span.span] -
                                                      prefix[span.start] - child.box.margin[axis])
                        
        self.grow_and_shrink_children(axis)
        
    def positions_and_aligment(self):
        """Позиционируем (с выравниванием) элементы"""
        
        # # print('TEMPLATE')
        # for i in range(len(self.row_template)):
        #     for j in range(len(self.column_template)):
        #         # print(self.children[i*len(self.column_template)+j].debug(), end=' ')
        #     # print()
        # # print('TEMPLATE2')
        # for i in range(len(self.row_template)):
        #     for j in range(len(self.column_template)):
        #         # print(self.children[i*len(self.column_template)+j].box.sizing, end=' ')
        #     # print()
        # # print('TEMPLATE3')
        # for i in self.row_template:
        #     # print(i)
        # for j in self.column_template:
        #     # print(j)
        # # print()
        
        
        for axis in [Axis.HORIZONTAL, Axis.VERTICAL]:
            template = self.get_template(axis)
            test_children = [PositionLayout(box=BoxModel(Sizing(width=child, height=child))) for child in template]
            test_position = FlexLayout(box=self.box, axis=axis, children=test_children, justify=self.justify, align=self.align)
            test_position.positions_and_aligment()
            
            test_children_walk = list(enumerate(test_children))
            if axis == Axis.HORIZONTAL:
                test_children_walk.reverse()
            # print('ОСЬ - ', axis)
            for index, template_child in test_children_walk:
                position = template_child.box.position[axis].value
                children = self.get_children_by_index(axis, index)
                # print('INDEX - ', index)
                for child in children:
                    # print(child.debug(),end=' ')
                    child.box.position[axis].value = position + child.box.margin.direction_gap(axis) # + self.box.padding.direction_gap(axis) # NOTE возможно причина бага 
                # print()
        self.positions_and_aligment_children()            
    
    def positions_and_aligment_children(self):
        done = set()
        for child in self.children:
            if child not in done:
                child.positions_and_aligment()
                done.add(child)
    
    def get_cell_max(self, axis, children: list[BaseLayout]):
        if not children:
            return float('inf')
        return min([child.box.sizing[axis].max + child.box.margin[axis] for child in children])
    
    def get_cell_min(self, axis, children: list[BaseLayout]):
        if not children:
            return 0
        return max([child.box.outer(axis) for child in children])
    
    def get_cell_min_min(self, axis, children: list[BaseLayout]):
        if not children:
            return 0
        return max([child.box.sizing[axis].min + child.box.margin[axis] for child in children])
    

    def get_sum_children(self, children: list[SizingValue]):
        return sum([child.value for child in children])
    
    def get_sum_min_children(self, children: list[SizingValue]):
        return sum([child.min for child in children])
    
    def get_children_by_index(self, axis, index):
        if axis.normal() == self.axis:
            return self.get_column(index)
        else:
            return self.get_row(index)
    
    def get_row(self, index):
        row_size = len(self.column_template)
        start = row_size*index
        end = start + row_size
        return self.children[start:end]
    
    def get_column(self, index):
        row_size = len(self.column_template)
        start = index
        return self.children[start::row_size]
    
    def get_template(self, axis):
        if axis.normal() == self.axis:
            return self.column_template
        else:
            return self.row_template
        
    def get_cell(self, axis, row, column):
        pass
    
    def group_by_grow_template(self, template: list[SizingValue]):
        growable: list[SizingValue] = []
        ungrowable: list[SizingValue] = []
        
        for child in template:
            if child.type.growable():
                growable.append(child)
            else:
                ungrowable.append(child)
        
        return growable, ungrowable
    
    def fix_relative_template(self, axis, template: list[SizingValue]):
        size = (self.box.sizing[axis].value - self.box.padding[axis])
        for child in template:
            if child.type == SizingValueType.RELATIVE:
                child.resize(child.fract * size)

    def fix_shrink_template(self, axis, template: list[SizingValue]):
        size = (self.box.sizing[axis].value - self.box.padding[axis])
        for child in template:
            if child.type == SizingValueType.SHRINK:    
                child_size = child.value
                child.limit_max(child_size)
    
    def get_space(self):
        return BaseLayout(self, id='*')
    
    @staticmethod
    def template_area_parser(string: str):
        mat = [row.split() for row in map(str.strip, string.strip().split('\n'))]
        row_size = len(mat)
        column_size = len(max(mat, key=len))
        
        template = []
               
        for row in mat:
            template.extend(row)
            template.extend(['*']*(column_size-len(row)))
        reversed_template = list(reversed(template))
    
        areas = set(template)
        areas.discard('*')
        areas.discard('.')
        areas = sorted(list(areas), key=lambda x: template.index(x))
        
        grid_places = {}
        
        for area in areas:
            left = template.index(area)
            right = len(template) - 1 - reversed_template.index(area)
            start_y, start_x = divmod(left, column_size)
            end_y, end_x = divmod(right, column_size)
            
            grid_places.update({
                area: GridPlace(
                    row=GridCellPlace(start=start_y,span=end_y-start_y+1),
                    column=GridCellPlace(start=start_x,span=end_x-start_x+1)
                )}
            )
        
        return grid_places, (column_size, row_size)
                
    def __hash__(self):
        return hash(id(self))
    
    def __eq__(self, value):
        return id(self) == id(self)
class ScrollLayout(BaseLayout):
    pass  

class WrapText(Protocol):
    def wrap(self, width: float) -> tuple[float, float]:
        """Отдаст новую высоту"""

@dataclass
class TextLayout(PositionLayout):
    target: WrapText = None
    
    def fit(self, axis: Axis):
        """Подстраиваем контейнер под содержимое на данной оси"""
        self.fit_children(axis)
        
        if not self.box.sizing[axis].type.resizeable():
            return
        
        self.box.sizing[axis].resize(self.box.sizing[axis].max - self.box.padding[axis])
        
    
    def grow_and_shrink(self, axis: Axis):
        """Растим или сжимаем содержимое""" 
        super().grow_and_shrink(axis)
        
        if axis == Axis.HORIZONTAL:
            width, height = self.target.wrap(self.box.inner_width)
            # width += self.box.padding.width
            # height += self.box.padding.height
            self.box.sizing.height.limit_min(height)
            self.box.sizing.height.limit_max(height)
            self.box.sizing.width.limit_min(width)
            self.box.sizing.width.limit_max(width)
            
    def positions_and_aligment(self):
        # print('позиционируем текст')
        return super().positions_and_aligment()
    
    def __hash__(self):
        return hash(id(self))
    
    def __eq__(self, value):
        return id(self) == id(self)