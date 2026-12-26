from core.event import EventBus, EventType, Event
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from gui.widget import BaseWidget

INPUT = EventType('input')
MOUSE = EventType('mouse', INPUT)
MOUSE_MOVE = EventType('move', MOUSE)
MOUSE_SCROLL = EventType('scroll', MOUSE)
MOUSE_BUTTON = EventType('button', MOUSE)
MOUSE_BUTTON_UP = EventType('up', MOUSE_BUTTON)
MOUSE_BUTTON_DOWN = EventType('down', MOUSE_BUTTON)
MOUSE_BUTTON_CLICK = EventType('click', MOUSE_BUTTON)
MOUSE_BUTTON_HOLD = EventType('hold', MOUSE_BUTTON)
KEYBOARD = EventType('key', INPUT)
KEYBOARD_UP = EventType('up', KEYBOARD)
KEYBOARD_DOWN = EventType('down', KEYBOARD)
KEYBOARD_CLICK = EventType('click', KEYBOARD)
KEYBOARD_HOLD = EventType('hold', KEYBOARD)
KEYBOARD_TEXT = EventType('text', KEYBOARD)
KEYBOARD_TEXT_MOTION = EventType('motion', KEYBOARD_TEXT)

WIDGET = EventType('widget')
WIDGET_STATE = EventType('state', WIDGET)
WIDGET_STATE_ON = EventType('on', WIDGET_STATE)
WIDGET_STATE_OFF = EventType('off', WIDGET_STATE)
WIDGET_COMMIT = EventType('commit', WIDGET)
WIDGET_FOCUSE = EventType('focuse', WIDGET)
WIDGET_HOVER = EventType('hover', WIDGET)
WIDGET_ACTIVE = EventType('active', WIDGET)
WIDGET_UNFOCUSE = EventType('unfocuse', WIDGET)
WIDGET_UNHOVER = EventType('unhover', WIDGET)
WIDGET_UNACTIVE = EventType('unactive', WIDGET)
WIDGET_DISABLE = EventType('disable', WIDGET)
WIDGET_ENABLE = EventType('enable', WIDGET)
HACK = EventType('hack')

SCENE = EventType('scene')


class MouseEvent(Event):
    x: int = None
    y: int = None
    dx: int = None
    dy: int = None
    scroll_x: int = None
    scroll_y: int = None
    scroll_lvl_x: int = None
    scroll_lvl_y: int = None
    buttons: dict[int, dict]
    active: bool = False
    
    def __init__(self, event_type, priority = 0, state: dict = None):
        super().__init__(event_type, priority)
        self.__dict__.update(state)
        self.state = state
        
class KeyBoardEvent(Event):
    text: str
    select: bool
    motion: int
    buttons: dict[int, dict]
    
    def __init__(self, event_type, priority = 0, state: dict = None):
        super().__init__(event_type, priority)
        self.__dict__.update(state)
        self.state = state

class WidgetEvent(Event):
    widget: 'BaseWidget'

    def __init__(self, event_type, priority = 0,
        widget=None, value=None):
        super().__init__(event_type, priority)
        self.widget = widget
        self.value = value