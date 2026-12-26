from pprint import pprint
from typing import Type
from dataclasses import dataclass, field, InitVar
from enum import Enum, auto

from pyglet.shapes import Rectangle, Circle, RoundedRectangle, Triangle, Line, Box, Polygon, MultiLine
from pyglet.text import Label
from pyglet.window.mouse import LEFT
from pyglet.window.key import MOTION_BACKSPACE, ENTER
from pyglet.graphics import Batch, Group

from core.Rect import Rect
from core.Animator import Animation, Animator, Easing
from gui.layout import (
    BoxModel,
    WrapText,
    Sizing, SizingValue, SizingValueType,
    Gap,
    Position, PositionValue, PositionValueType,
    Anchor, AnchorValue, AnchorValueType,
    GridPlace, GridCellPlace,
    Axis, Justify, Align
    )
from gui.Color import Color
from gui.style import StyleManager, Selector
from gui.ui_event import *

# from core.tools.common import trc
# print = trc(__file__)

from gui.style import (
    NORMAL,
    HOVERED,
    FOCUSED,
    ACTIVED,
    DISABLED
) 
from gui.layout import BaseLayout, PositionLayout, FlexLayout, GridLayout
from gui.ui_event import EventBus

from json import loads, dumps, JSONDecodeError

def parse_json_object(obj):
    if type(obj) == str:
        try:
            return loads(obj)
        except JSONDecodeError:
            pass 
    return obj

class BaseWidget:
    parent: 'BaseWidget'
    children: list['BaseWidget']
    handlers: list[int, callable]
    box_model: 'BoxModel' = None
    state: int
    styles: 'StyleManager'
    bus: 'EventBus'
    layout: 'BaseLayout'
    
    TAG = None
    
    def __init__(self, parent: 'BaseWidget'=None, widget_class=None, widget_id=None, **styles):
        self.parent = parent
        self.state = NORMAL
        self._id = widget_id or str(id(self))
        self._class = widget_class.split() if widget_class else None
        self.styles = parent._get_styles()
        self.local_style(styles)
        self.TAG = self.styles.get_style(self.get_select(), 'tag', self.TAG)
        self.children = []
        self.handlers = []
        self.bus = parent._get_bus()
        self.box_model = self._get_box()
        self.layout = self._get_layout()
        parent.push(self)
        self.init()

    def __iter__(self):
        return list(self.children)
    
    def get_root(self):
        return self.parent.get_root() 
    
    def update_layuot(self):
        for child in self.children:
            child.update_layuot()
        self.box_model = self._get_box()
        self.layout = self._get_layout()
        for child in self.children:
            self.layout.push(child.layout)

    def local_style(self, styles: dict):
        for key, value in styles.items():
            self.styles.set_style(
                Selector(
                    self.state, self._id, None, self.TAG
                ),
                key, value
            )
    
    
    def bind(self, event_type: 'EventType', handler: callable):
        """Вешаем обработчики"""
        self.bus.on(event_type)(handler)
        self.handlers.append((event_type, handler))
    
    def init(self):
        """Инициализируем виджет"""
    
    def push(self, *widgets: 'BaseWidget'):
        self.children.extend(widgets)
        for widget in widgets:
            self.layout.push(widget.layout)
    
    def _get_bus(self) -> 'EventBus':
        return self.bus
        
    def _get_layout(self):
        """Получение макета виджета"""
        display_mode = self.styles.get_style(self.get_select(), 'display', 'block')
        justify = self.styles.get_style(self.get_select(), 'justify', 'start')
        align = self.styles.get_style(self.get_select(), 'align', 'start')
        axis = self.styles.get_style(self.get_select(), 'axis', True)
        reversed = self.styles.get_style(self.get_select(), 'reversed', False)
        duraction: str = self.styles.get_style(self.get_select(), 'duraction', None)
        if duraction is not None:
            if duraction.endswith('reverse'):
                reversed = True
            axis = not duraction.startswith('row')
                
        match display_mode:
            case 'flex':
                return FlexLayout(
                    box=self.box_model,
                    id=self._id,
                    axis=Axis(axis),
                    justify=Justify[justify.upper()],
                    align=Align[align.upper()],
                    reversed=reversed
                    )

            case 'grid':
                viewport = self.styles.get_style(Selector(), 'viewport', (100, 100))
                root_font_size = self.styles.get_style(Selector(), 'root_font_size', (100, 100))
        
                tmp = self.styles.get_style(self.get_select(),'grid_template_area', None)
                row_template = [SizingValue(*self._parse_size(size, viewport, root_font_size)) for size in self.styles.get_style(self.get_select(), 'row_template', '').strip().split()]
                column_template = [SizingValue(*self._parse_size(size, viewport, root_font_size)) for size in self.styles.get_style(self.get_select(), 'column_template', '').strip().split()]
                
                return GridLayout(
                    box=self.box_model,
                    id=self._id,
                    axis=Axis(axis),
                    row_template=row_template,
                    column_template=column_template,
                    justify=Justify[justify.upper()],
                    align=Align[align.upper()],
                    area_template=tmp
                )
            
            case 'position':
                return PositionLayout(
                    box=self.box_model,
                    id=self._id
                )

            case 'block':
                return FlexLayout(
                    box=self.box_model,
                    id=self._id
                )
            
    @staticmethod
    def _parse_size(value, viewport: tuple[float, float], root_font_size: float):
        cut = None
        type = SizingValueType.SHRINK
        # type = SizingValueType.FIT # NOTE Стaрый вариант
        fract = 1
        if not isinstance(value, str):
           if value is None:
               return 0, type, fract
           type = SizingValueType.FIXED
           return float(value), type, fract
        
        value = value.strip()
        if value.endswith('auto'):
            return 0, type, fract
        if value.endswith('fit'):
            type = SizingValueType.FIT
            return 0, type, fract
        elif value.endswith('px'):
            type = SizingValueType.FIXED
            return float(value[:-2]), type, fract
        elif value.endswith('rem'):
            type = SizingValueType.FIXED
            return float(value[:-3]) * root_font_size, type, fract
        elif value.endswith('vw'):
            type = SizingValueType.FIXED
            return float(value[:-2]) * viewport[0] / 100, type, fract
        elif value.endswith('vh'):
            type = SizingValueType.FIXED
            return float(value[:-2]) * viewport[1] / 100, type, fract
        elif value.endswith('%'):
            type = SizingValueType.RELATIVE
            fract = float(value[:-1]) / 100
            return 0, type, fract
        elif value.endswith('fr'):
            type = SizingValueType.GROW
            fract = float(value[:-2])
            return 0, type, fract
        else:
            type = SizingValueType.FIXED
            return float(value), type, fract    
        
        
    def _get_styles(self):
        return self.styles
        
    def update(self, dt):
        """Обновление от сцены"""
        for child in self.children:
            child.update(dt)
    
    def fix_box(self, box: BoxModel):
        """Исправляем коробку, под виджет"""
    
    def render(self, batch=None):
        """Создать визуальное представление виджета"""
        if batch is None:
            batch = self.get_root().batch
        for child in self.children:
            child.render(batch)

    def resize(self):
        """Изменить визуальное представление виджета"""
        for child in self.children:
            child.resize()
    
    def click(self):
        pass
    
    def hover(self):
        pass
    
    def unhover(self):
        pass
    
    def focuse(self):
        pass
    
    def unfocuse(self):
        pass
    
    def active(self):
        pass
    
    def disactive(self):
        pass
        
    def disable(self):
        """Отключить виджет"""

    def enable(self):
        """Включить виджет"""
        
    def commit(self):
        self.bus.emit(WidgetEvent(WIDGET_COMMIT, widget=self, value=(self.value if isinstance(self, WidgetWithValue) else None)))
    
    def get_select(self):
        return Selector(self.state, self._id, self._class, self.TAG)
    
    def __delete__(self, instance):
        if self.bus is None:
            return
        self.delete()
    
    def delete(self):
        for et, handler in self.handlers:
            self.bus.off(et, handler)
        self.bus = None
        
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        pass    
    
    def _get_box(self):
        # pprint(list(self.get_select().search()))
        padding = self.styles.get_style(self.get_select(), 'padding', [0])
        margin = self.styles.get_style(self.get_select(), 'margin', [0])
        
        viewport = self.styles.get_style(Selector(), 'viewport', (100, 100))
        root_font_size = self.styles.get_style(Selector(), 'root_font_size', (100, 100))
        
        size = self.styles.get_style(self.get_select(), 'size', (None, None))
        width, height = (size.split()) if type(size) == str else size
        width = self.styles.get_style(self.get_select(), 'width', width)
        height = self.styles.get_style(self.get_select(), 'height', height)
        wv, wt, wf = self._parse_size(width, viewport, root_font_size)
        hv, ht, hf = self._parse_size(height, viewport, root_font_size)
        
        min_width, min_height = self.styles.get_style(self.get_select(), 'min_size', (0, 0))
        min_width = self.styles.get_style(self.get_select(), 'min_width', min_width)
        min_height = self.styles.get_style(self.get_select(), 'min_height', min_height)
        min_w, _, _ = self._parse_size(min_width, viewport, root_font_size)
        min_h, _, _ = self._parse_size(min_height, viewport, root_font_size)
        
        max_width, max_height = self.styles.get_style(self.get_select(), 'max_size', ('inf', 'inf'))
        max_width = self.styles.get_style(self.get_select(), 'max_width', max_width)
        max_height = self.styles.get_style(self.get_select(), 'max_height', max_height)
        max_w, _, _ = self._parse_size(max_width, viewport, root_font_size)
        max_h, _, _ = self._parse_size(max_height, viewport, root_font_size)
        
        
        
        area_name = self.styles.get_style(self.get_select(), 'area_name', None)
        grid_column = self.styles.get_style(self.get_select(), 'grid_column', [])
        grid_row = self.styles.get_style(self.get_select(), 'grid_row', [])
        
        print(self._id)
        print(wv, wt, wf)
        return BoxModel(
            sizing=Sizing(width=SizingValue(value=wv, min=min_w, max=max_w, type=wt, fract=wf),
                          height=SizingValue(value=hv, min=min_h, max=max_h, type=ht, fract=hf)
                          ),
            padding=Gap.css_notation(*padding),
            margin=Gap.css_notation(*margin),
            grid_place=GridPlace(
                row=GridCellPlace(*grid_row),
                column=GridCellPlace(*grid_column),
                name=area_name
            )
        )
    
class Panel(BaseWidget):
    TAG = 'panel'
    
    def init(self):
        super().init()        
        self.bind(MOUSE, self.mouse_move)
        
    def mouse_move(self, event: MouseEvent):
        if self._class and ('hide' in self._class):
            return
        rect = Rect.from_rect(self.box_model.rect())
        if (event.x, event.y) in rect:
            # print('Попали в виджет')
            # print(rect)
            # pprint(event.state)
            return
        
    def render(self, batch):
        super().render(batch)
        rect = Rect.from_rect(self.box_model.rect())
        color = self.styles.get_style(self.get_select(), 'color', (Color.LOW,)*3)
        
        self.view_rectangle = Rectangle(
            rect.x, rect.y, rect.w, rect.h,
            color, batch=batch
        )

    def resize(self):
        super().resize()
        rect = Rect.from_rect(self.box_model.rect())

        rect.edit(self.view_rectangle)   

class Space(BaseWidget):
    TAG = 'space'

from gui.layout import WrapText, TextLayout

class Text(BaseWidget, WrapText):
    TAG = 'text'
    text: str = ''
    
    def __init__(self, parent = None, widget_class=None, widget_id=None, text='', **styles):
        self.view_text = None
        self.parent = parent
        self.state = NORMAL
        self._id = widget_id or str(id(self))
        self._class = widget_class.split() if widget_class else None
        self.styles = parent._get_styles()
        self.local_style(styles)
        self.TAG = self.styles.get_style(self.get_select(), 'tag', self.TAG)
        self.children = []
        self.handlers = []
        self.text = self.styles.get_style(self.get_select(), 'text', text)
        self.bus = parent._get_bus()
        self.box_model = self._get_box()
        self.layout = self._get_layout()
        parent.push(self)
        self.init()
    
    def size_test(self, width):
        color = self.styles.get_style(self.get_select(), 'color', (255,)*4)
        weight = self.styles.get_style(self.get_select(), 'weight', 'normal') 
        italic = self.styles.get_style(self.get_select(), 'italic', False) 
        font_name = self.styles.get_style(self.get_select(), 'font_name', 'Times New Roman') 
        font_size = self.styles.get_style(self.get_select(), 'font_size', 14)
        text_align = self.styles.get_style(self.get_select(), 'text_align', 'left') 
        
        view_text = Label(
            (max(self.text.replace('\n', ' ').split(), key=len) if self.text and self.text.replace('\n', ' ').split() else ''),
            0, 0, 0,
            width, 1,
            multiline=True,
            color=color, batch=None,
            weight=weight,
            italic=italic,
            font_name=font_name,
            font_size=font_size,
            anchor_y="bottom",
            align=text_align
        )
        minwidth = view_text.content_width
        view_text.text = self.text 
        maxwidth = view_text.content_width
        if self.view_text is None:
            self.view_text = view_text
        else:
            self.view_text.height = 1

        return minwidth, maxwidth
    
    def wrap(self, width):
        self.view_text.width = width + 2

        return (self.view_text.content_width, self.view_text.content_height)
    
    def update_text(self, new):
        self.text = new
        self.styles.set_style(Selector(
            self.state, self._id, None, None), 'text', new)
        if self.text != self.view_text.text:
            self.view_text.text = self.text
            self.view_text.visible = False
    
    def _resize_text(self):
        rect = Rect.from_rect(self.box_model.rect())
        self.view_text.visible = True
        self.view_text.x = rect.x
        self.view_text.y = rect.y
        self.view_text.width = rect.w + 2
        self.view_text.height = rect.h

    def resize(self):
        super().resize()
        self._resize_text()
    
    def render(self, batch):
        super().render(batch)
        self._resize_text()
        self.view_text.batch = batch
        self.view_text.visible = True
        
    def _get_box(self):
        padding = self.styles.get_style(self.get_select(), 'padding', [0])
        margin = self.styles.get_style(self.get_select(), 'margin', [0])
        # minw, minh = self.styles.get_style(self.get_select(), 'size', (10,10))
        minw, minh = 10, 10
        area_name = self.styles.get_style(self.get_select(), 'area_name', None)
        grid_column = self.styles.get_style(self.get_select(), 'grid_column', [])
        grid_row = self.styles.get_style(self.get_select(), 'grid_roHw', [])
        minwt, maxwt = self.size_test(float('inf'))
        
        return BoxModel(
            sizing=Sizing(width=SizingValue(min=max(minw, minwt), max=maxwt, type=SizingValueType.GROW),
                          height=SizingValue(min=minh, max=float('inf'), type=SizingValueType.GROW)
                          ),
            padding=Gap.css_notation(*padding),
            margin=Gap.css_notation(*margin),
            grid_place=GridPlace(
                row=GridCellPlace(*grid_row),
                column=GridCellPlace(*grid_column),
                name=area_name
            ),
            position=Position(
                x=PositionValue.center(),
                y=PositionValue.center(),
            ),
            anchor=Anchor(
                x=AnchorValue.center(),
                y=AnchorValue.center()
            )
        )
    
    def _get_layout(self):
        return TextLayout(box=self.box_model, target=self)
    
class Button(Panel):
    TAG = 'button'
    
    def __init__(self, parent = None, widget_class=None, widget_id=None, text='', **styles):
        super().__init__(parent, widget_class, widget_id, **styles)
        self.text = Text(self, widget_class, widget_id, text=text, tag=self.TAG+'@content', **styles)

    def init(self):
        super().init()        
        self.bind(MOUSE, self.mouse_move)
        self.flag = False
        self.block = False 

    def mouse_move(self, event: MouseEvent):
        rect = Rect.from_rect(self.box_model.rect())
        push = event.buttons.get(LEFT, {}).get('value')
        if not push:
            self.flag = False
            self.block = False
            return
        
        if (event.x, event.y) in rect:
            if self.flag or self.block:
                return
            self.flag = True
            self.commit()
        else:
            self.block = True

class WidgetWithValue(BaseWidget):
    def init(self):
        self.value = parse_json_object(self.styles.get_style(self.get_select(), 'value', None))
        # print('value =',self.value, type(self.value))
        return super().init()

class CheckBox(WidgetWithValue, BaseWidget):
    '''Поле, которое можно отметить или не отметить'''
    TAG = 'check'
    
    def init(self):
        super().init()        
        self.bind(MOUSE, self.mouse_move)
        self.flag = False
        self.block = False
    
    def mouse_move(self, event: MouseEvent):
        rect = Rect.from_rect(self.box_model.rect())
        push = event.buttons.get(LEFT, {}).get('value')
        if not push:
            self.flag = False
            self.block = False
            return
        if (event.x, event.y) in rect:
            if self.flag or self.block:
                return
            self.flag = True
            self.value = not self.value
            self.commit()
            self.accent.visible = bool(self.value)
        else:
            self.block = True

    def calc_accent(self):
        rect = Rect.from_rect(self.box_model.rect())
        border = self.styles.get_style(self.get_select(), 'border', 1)
        
        size = min(rect.width, rect.height) - border
        x1, y1 = rect.x + border/2 + 1*size / 5, rect.y + border/2 + 3*size / 5 - size / 10
        x2, y2 = rect.x + border/2 + 2*size / 5, rect.y + border/2 + 2*size / 5 - size / 10
        x3, y3 = rect.x + border/2 + 4*size / 5, rect.y + border/2 + 4*size / 5 - size / 10

        return size / 10, (x1, y1), (x2, y2), (x3, y3)

    def render(self, batch):
        super().render(batch)
        rect = Rect.from_rect(self.box_model.rect())
        
        color = self.styles.get_style(self.get_select(), 'color', (Color.LOW,)*3)
        color2 = self.styles.get_style(Selector(self.state, self._id, self._class, self.TAG + '@accent'), 
                'color', (250, 250, 0,))
        border = self.styles.get_style(self.get_select(), 'border', 1)
        
        self.view_frame = Box(x=rect.x, y=rect.y, width=rect.width, height=rect.height, 
            thickness=border, color=color, batch=batch,
            group=Group(order=1)               
                              )
        thickness, p1, p2, p3 = self.calc_accent()
        self.accent = MultiLine(
            p1, p2, p3,
            color=color2, batch=batch,
            thickness=thickness,
            group=Group(order=1)
        )
        self.accent.visible = bool(self.value)        
    
    def resize(self):
        super().resize()
        rect = Rect.from_rect(self.box_model.rect())
        
        rect.edit(self.view_frame)

        thickness, p1, p2, p3 = self.calc_accent()
        self.accent = MultiLine(
            p1, p2, p3,
            color=self.accent.color, batch=self.accent.batch,
            thickness=thickness,
            group=self.accent.group       
        )
        self.accent.visible = bool(self.value)

class Slider(WidgetWithValue, BaseWidget):
    '''Ползунок для значения от 0 до 1'''
    TAG = 'slider'
    
    def init(self):
        super().init()        
        self.bind(MOUSE, self.mouse_move)
        self.block = False
        self.flag = False
    
    def mouse_move(self, event: MouseEvent):
        rect = Rect.from_rect(self.box_model.rect())
        hit = ((event.x, event.y) in self.view_track) or ((event.x, event.y) in self.view_thumb)
        push = event.buttons.get(LEFT, {}).get('value')

        if not push:
            if self.flag:
                self.commit()
            self.flag = False
            self.block = False
            return
                
        if not self.flag:
            if hit and not self.block:
                self.flag = True
            else:
                self.block = True
                return

        self.value = self.calc_value(event.x)
        self.commit()
        self.view_thumb.x = self.calc_thumb()
        self.view_range.width = rect.width * self.value

    def calc_value(self, x):
        rect = Rect.from_rect(self.box_model.rect())
        start = rect.x
        end = rect.x + rect.width
        return (min(max(x, start), end) - start) / rect.width
    
    def calc_thumb(self):
        rect = Rect.from_rect(self.box_model.rect())
        
        start = rect.x
        end = rect.x + rect.width
        # print(end, start, self.value)
        return (start + (end - start) * self.value)
    
    def render(self, batch):
        super().render(batch)
        if self.value is None:
            self.value = 0.0
            
        rect = Rect.from_rect(self.box_model.rect())
        color = self.styles.get_style(self.get_select(), 'color', (Color.LOW,)*3)
        color2 = self.styles.get_style(Selector(self.state, self._id, self._class, self.TAG + '@thumb'), 
                'color', (250, 250, 0,))
        
        self.view_track = RoundedRectangle(
            x=rect.x, y=rect.y, width=rect.width, height=rect.height, radius=rect.height/2, color=color, batch=batch,
            group=Group(order=1)
        )
        
        self.view_range = RoundedRectangle(
            x=rect.x, y=rect.y, width=rect.width, height=rect.height, radius=rect.height/2, color=color2, batch=batch,
            group=Group(order=1)
        )
        
        self.view_thumb = Circle(
            x=self.calc_thumb(), y=rect.y + rect.height/2,
            radius=rect.height, color=color2, batch=batch,
            group=Group(order=1)
        )
        self.view_range.width = rect.width * self.value
    
    def resize(self):
        super().resize()
        rect = Rect.from_rect(self.box_model.rect())
        
        rect.edit(self.view_track)
        rect.edit(self.view_range)
        
        self.view_thumb.x = self.calc_thumb()
        self.view_thumb.y = rect.y + rect.height/2
        self.view_thumb.radius = rect.height

        self.view_range.width = rect.width * self.value

class ProgressBar(WidgetWithValue, BaseWidget):
    '''Линия загрузки'''
    TAG = 'progress'
    
    def render(self, batch):
        super().render(batch)
        if self.value is None:
            self.value = 0.7
            
        rect = Rect.from_rect(self.box_model.rect())
        color = self.styles.get_style(self.get_select(), 'color', (Color.LOW,)*3)
        color2 = self.styles.get_style(Selector(self.state, self._id, self._class, self.TAG + '@track'), 
                'color')
        
        self.view_track = Rectangle(
            x=rect.x, y=rect.y, width=rect.width, height=rect.height, color=color2, batch=batch,
            group=Group(order=1)
        )
        
        self.view_range = Rectangle(
            x=rect.x, y=rect.y, width=rect.width, height=rect.height, color=color, batch=batch,
            group=Group(order=1)
        )
        
        self.view_range.width = rect.width * self.value
    
    def resize(self):
        super().resize()
        rect = Rect.from_rect(self.box_model.rect())

        rect.edit(self.view_track)
        rect.edit(self.view_range)
        

from pyglet.text.caret import Caret
from pyglet.text.layout import IncrementalTextLayout
from pyglet.text.document import UnformattedDocument

class TextCtrl(WidgetWithValue, BaseWidget):
    '''Ввод текста'''
    TAG = 'ctrl'
    
    def init(self):
        self.listen = False
        self.flag = False 
        self.block = False
        
        super().init()
        color = self.styles.get_style(self.get_select(), 'color', (255,)*4)
        weight = self.styles.get_style(self.get_select(), 'weight', 'normal') 
        italic = self.styles.get_style(self.get_select(), 'italic', False) 
        font_name = self.styles.get_style(self.get_select(), 'font_name', 'Times New Roman') 
        font_size = self.styles.get_style(self.get_select(), 'font_size', 14) 
        text_align = self.styles.get_style(self.get_select(), 'text_align', 'center') 
        
        self.enter_document = UnformattedDocument()
        self.enter_document.set_style(0, 0, {
            'color': color,
            'font_size': font_size,
            'font_name': font_name,
            'italic': italic,
            'weight': weight,
            'align': text_align
            })
        font = self.enter_document.get_font()
        self.font_height = font.ascent - font.descent
        self.box_model.sizing.height.limit_min(self.font_height)
        
        self.bind(KEYBOARD_TEXT, self.text_entry)
        self.bind(MOUSE, self.mouse_move)
    
    def flush_caret(self):
        self.caret.visible = False
        self.caret.layout = self.enter_layout
    
    def commit(self):
        new = self.enter_document.text.strip()
        if new != self.value:
            self.value = new
            super().commit()

    def mouse_move(self, event: MouseEvent):
        rect = Rect.from_rect(self.box_model.rect())
        hit = ((event.x, event.y) in rect)
        push = event.buttons.get(LEFT, {}).get('value')

        if not push:
            self.block = False
            self.flag = False
            return
        
        if not self.flag:
            if hit and not self.block:
                self.flag = True
            else:
                self.flag = False
                self.block = True
                self.flush_caret()
                if self.listen:
                    self.commit()
                self.listen = False
                return
            
        self.listen = True
        if not self.enter_document.text: # HACK
                self.caret.on_text('x')
                self.caret.on_text_motion(MOTION_BACKSPACE)
        if (event.dx or event.dy):
            self.caret.on_mouse_drag(event.x, event.y, 0, 0, 0, 0)
        else:
            self.caret.on_mouse_press(event.x, event.y, 0, 0)
    
    def update_layuot(self):
        super().update_layuot()
        self.box_model.sizing.height.limit_min(self.font_height)

    def text_entry(self, event: KeyBoardEvent):
        if not self.listen:
            return
        
        if event.text in ('\n', '\r'):
            self.listen = False
            self.flush_caret()
            self.commit()
            return

        if event.motion:
            if event.select:
                self.caret.on_text_motion_select(event.motion)
            else:
                self.caret.on_text_motion(event.motion)
        else:
            self.caret.on_text(event.text)
            
    def render(self, batch):
        rect = Rect.from_rect(self.box_model.rect())
        color2 = self.styles.get_style(Selector(self.state, self._id, self._class, self.TAG + '@frame'), 'color', (Color.LOW,)*3)
        color3 = self.styles.get_style(Selector(self.state, self._id, self._class, self.TAG + '@caret'), 'color', (Color.LOW,)*3)
        border = self.styles.get_style(self.get_select(), 'border', 1)
        
        self.view_line = Rectangle(x=rect.x, y=rect.y, 
            width=rect.width, height=border,
            color=color2, batch=batch,
            group=Group(order=1))
        
        self.enter_layout = IncrementalTextLayout(self.enter_document, rect.x, rect.y, 
            0, rect.width, self.font_height, batch=batch, group=Group(order=1))
        self.caret = Caret(self.enter_layout, color=color3, batch=batch)

        self.view_rectangle = Rectangle(
            rect.x, rect.y, rect.w, rect.h,
            (100,100,100,100), batch=batch
        )
        self.enter_document.text = str(self.value)
        self.flush_caret()
        
        return super().render(batch)
     
    def resize(self):
        super().resize()
        rect = Rect.from_rect(self.box_model.rect())

        rect.edit(self.view_rectangle)
        rect.edit(self.view_line)
        border = self.styles.get_style(self.get_select(), 'border', 1)
        self.view_line.height = border
        self.enter_layout.position = rect.x, rect.y, 0
        self.enter_layout.width = rect.width
        self.flush_caret()

class Stepper(BaseWidget):
    '''Листать пункты меню'''
    TAG = 'stepper'

class ComboBox(BaseWidget):
    '''Выбрать пункт из выпадающего списка'''
    TAG = 'combo'
    
class Image(BaseWidget):
    TAG = 'image'
    '''Изображение'''
    
class Canvas(BaseWidget):
    TAG = 'canvas'
    '''Элемент, для контроля над которым используеться скрипт сцены'''
    
    