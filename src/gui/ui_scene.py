from gui.ui_event import *
from core.tools.on_events import MouseEvents, KeyBoardEvents


MouseEvents
KeyBoardEvents

class VirtualButton:
    """Виртуальная кнопка с поддержкой мета-жестов"""
    code: int
    value: bool = False
    timer: float = 0
    down_time: float
    up_time: float
    click_strike: int = 0
    hold_strike: int = 0
    
    CLICK_DELAY = 100 / 1000
    MOTION_DELAY = 100 / 1000
    
    def __init__(self, code):
        self.code = code
        self.timer = 0
        self.down_time = 0
        self.up_time = 0
        self.click_strike = 0
        self.hold_strike = 0
        
    def up(self):
        self.up_time = self.timer
        self.value = False

        if (self.up_time - self.down_time) > self.CLICK_DELAY:
            self.hold()
        else:
            self.click()
        
    def click(self):
        self.click_strike += 1
        
    def hold(self):
        self.hold_strike += 1
    
    def down(self):
        self.down_time = self.timer
        self.value = True
    
    def update(self, dt):
        self.timer += dt
        if self.value:
            return
        
        if (self.timer - self.up_time) > self.MOTION_DELAY:
            self.hold_strike = 0
            self.click_strike = 0

    def get(self):
        return dict(
            code=self.code,
            value=self.value,
            click=self.click_strike,
            hold=self.hold_strike
        )
    
    
class VirtualMouse:
    """Виртуальная мышка, для единого апи"""
    
    x: int = None
    y: int = None
    dx: int = None
    dy: int = None
    scroll_x: int = None
    scroll_y: int = None
    scroll_lvl_x: int = None
    scroll_lvl_y: int = None
    vbuttons: dict[int, VirtualButton]
    active: bool = False
    blocked: bool = False

    def __init__(self, bus: 'EventBus'):
        self.bus = bus
        self.events = []
        
        self.x: int = float('NaN')
        self.y: int = float('NaN')
        self.dx: int = 0
        self.dy: int = 0
        self.scroll_x: int = 0
        self.scroll_y: int = 0
        self.scroll_lvl_x: int = 0
        self.scroll_lvl_y: int = 0
        self.vbuttons: dict[int, VirtualButton] = {}
        self.active: bool = False

    def get(self):
        return dict(
            x = self.x,
            y = self.y,
            dx = self.dx,
            dy = self.dy,
            scroll_x = self.scroll_x,
            scroll_y = self.scroll_y,
            scroll_lvl_x = self.scroll_lvl_x,
            scroll_lvl_y = self.scroll_lvl_y,
            buttons = {key: btn.get() for key, btn in self.vbuttons.items()},
        ) 

    def update(self, dt):
        self.dx = 0
        self.dy = 0
        for btn in self.vbuttons.values():
            btn.update(dt)
            
        for event in self.events:
            self.bus.emit(event)
        self.events.clear()
        
    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        """Рысканье курсора"""
        self.x = x
        self.y = y
        self.dx += dx
        self.dy += dy
        self.active = True
        self.events.append(
            MouseEvent(
                MOUSE_MOVE, 0, self.get()
            )
        )

    def on_mouse_enter(self, x, y):
        """Мышь попала в окно"""
        self.x = x
        self.y = y
        self.dx = 0
        self.dy = 0
        self.active = True
        self.events.append(
            MouseEvent(
                MOUSE_MOVE, 0, self.get()
            )
        )
        
    def on_mouse_leave(self, x, y):
        """Мышь вышла из окна"""
        self.x = float('NaN')
        self.y = float('NaN')
        self.dx = 0
        self.dy = 0       
        self.active = False 
        self.events.append(
            MouseEvent(
                MOUSE_MOVE, 0, self.get()
            )
        )
    
    def on_mouse_motion(self, x, y, dx, dy):
        """Движение курсора"""
        self.x = x
        self.y = y
        self.dx += dx
        self.dy += dy 
        self.active = True
        self.events.append(
            MouseEvent(
                MOUSE_MOVE, 0, self.get()
            )
        )
    
    def on_mouse_press(self, x, y, button, modifiers):
        """Нажали кнопку мышы"""
        self.x = x
        self.y = y
        self.active = True
        btn = self.vbuttons.get(button)
        if btn is None:
            btn = VirtualButton(button)
            self.vbuttons[button] = btn
        btn.down()
        self.events.append(
            MouseEvent(
                MOUSE_BUTTON_DOWN, 0, self.get()
            )
        )
        
    def on_mouse_release(self, x, y, button, modifiers):
        """Отпустили кнопку мышы"""
        self.x = x
        self.y = y
        self.active = True
        btn = self.vbuttons.get(button)
        if btn is None:
            btn = VirtualButton(button)
            self.vbuttons[button] = btn
        btn.up()
        self.events.append(
            MouseEvent(
                MOUSE_BUTTON_UP, 0, self.get()
            )
        )
    
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        """Листаем колёсико мыши"""
        self.x = x
        self.y = y
        self.scroll_x = scroll_x
        self.scroll_lvl_x += scroll_x
        self.scroll_y = scroll_y
        self.scroll_lvl_y += scroll_y
        self.active = True
        self.events.append(
            MouseEvent(
                MOUSE_SCROLL, 0, self.get()
            )
        )

class VirtualKeyBoard:
    vbuttons: dict[int, VirtualButton]
    
    def __init__(self, bus: 'EventBus'):
        self.bus = bus
        self.events = []
      
        self.vbuttons: dict[int, VirtualButton] = {}
        self.motion = 0
        self.select = False
        self.active: bool = False
        self.text = ''

    def get(self):
        return dict(
            text = self.text,
            select = self.select,
            motion = self.motion,
            buttons = {key: btn.get() for key, btn in self.vbuttons.items()},
        ) 

    def update(self, dt):
        self.motion = 0
        self.select = False
        self.text = ''
        
        for btn in self.vbuttons.values():
            btn.update(dt)
            
        for event in self.events:
            self.bus.emit(event)
        self.events.clear()
    
    def on_key_press(self, symbol, modifiers):
        """Нажали кнопку клавиатуры"""
        btn = self.vbuttons.get(symbol)
        if btn is None:
            btn = VirtualButton(symbol)
            self.vbuttons[symbol] = btn
        btn.down()
        self.events.append(
            MouseEvent(
                KEYBOARD_DOWN, 0, self.get()
            )
        )
    
    def on_key_release(self, symbol, modifiers):
        """Отпустили кнопку клавиатуры"""
        btn = self.vbuttons.get(symbol)
        if btn is None:
            btn = VirtualButton(symbol)
            self.vbuttons[symbol] = btn
        btn.up()
        self.events.append(
            MouseEvent(
                KEYBOARD_UP, 0, self.get()
            )
        )
    
    def on_text(self, text):
        """Напечатали тектс"""
        self.select = False
        self.text = text
        self.events.append(
            MouseEvent(
                KEYBOARD_TEXT, 0, self.get()
            )
        )
    
    def on_text_motion(self, motion):
        """Жест ввода тектса"""
        self.select = False
        self.motion = motion
        self.events.append(
            MouseEvent(
                KEYBOARD_TEXT_MOTION, 0, self.get()
            )
        )

    def on_text_motion_select(self, motion):
        """Жест ввода тектса выбраного"""
        self.select = True
        self.motion = motion
        self.events.append(
            MouseEvent(
                KEYBOARD_TEXT_MOTION, 0, self.get()
            )
        )
        

from gui.widget import BaseWidget
from gui.style import StyleManager, Selector
from gui.layout import (BaseLayout,
                        BoxModel,
                        PositionLayout,
                        FlexLayout,
                        Sizing, 
                        SizingValue,
                        SizingValueType)
from pyglet.graphics import Batch

class Root:
    '''Корневой элемент, для иерархии виджетов'''
    parent = None
    children: list['BaseWidget']
    styles: 'StyleManager'
    bus: 'EventBus'
    layout: 'BaseLayout'
    
    def __init__(self, viewport_width, viewport_height, style: 'StyleManager' = None, batch: Batch = None):
        self.children = []
        self.f_resize = False
        self.batch = batch or Batch()
        self.styles = style or StyleManager()
        self.styles.set_style(Selector(), 'viewport', (viewport_width, viewport_height))
        self.bus = EventBus()
        self.mouse = VirtualMouse(self.bus)
        self.key = VirtualKeyBoard(self.bus) # НЕ ДОД
        
        self.create_root_layout()
        self.bus.on(WIDGET_COMMIT)(self.on_commit)
    
    @staticmethod
    def get_element(root, id):
        for c in root.children:
            if c._id == id:
                return c
            elem = Root.get_element(c, id)
            if elem is not None:
                return elem
    
    def create_root_layout(self):
        viewport_width, viewport_height = self.styles.get_style(
            Selector(), 'viewport', (100, 100)
        )

        self.layout = PositionLayout(box=BoxModel(
            sizing=Sizing(
                width=SizingValue(
                    value=viewport_width,
                    type=SizingValueType.FIXED
                    ),
                height=SizingValue(
                    value=viewport_height,
                    type=SizingValueType.FIXED
                )
            )
        ))

    def on_commit(self, event: WidgetEvent):
        print("Получены данные от виджета на сцене")
        print("WIDGET_TYPE =", type(event.widget))
        print("VALUE =", event.value)

    def on_hack(self, evn: Event):
        self.master.push_handlers(evn.caret)
    
    def _get_bus(self) -> 'EventBus':
        return self.bus
    
    def _get_styles(self):
        return self.styles
    
    def push(self, *widgets: 'BaseWidget'):
        self.children.extend(widgets)
        for widget in widgets:
            self.layout.push(widget.layout)
    
    def resize(self, width=None, height=None):
        if width is None or height is None:
            width, height = self.styles.get_style(Selector(), 'viewport', (100,100))
        self.styles.set_style(Selector(), 'viewport', (width, height))
        self.f_resize = True
        
    def render(self):
        self.layout.render()
        for c in self.children:
            c.render(self.batch)

    def update_resize(self):
        self.f_resize = False

        self.create_root_layout()

        for c in self.children:
            c.update_layuot()
        for child in self.children:
            self.layout.push(child.layout)

        self.layout.render()

        for c in self.children:
            c.resize()
    
    def update(self, dt):
        if self.f_resize:
            return self.update_resize()
        
        self.mouse.update(dt)
        self.key.update(dt)
        for c in self.children:
            c.update(dt)
        self.bus.update()
            
    def delete(self):
        for c in self.children:
            c.delete()
    
    def get_root(self):
        return self
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc, tb):
        self.render()