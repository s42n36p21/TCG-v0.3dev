from typing import List, Dict
from pyglet.text.caret import Caret
from pyglet.text import decode_attributed
from pyglet.text.layout import IncrementalTextLayout
from pyglet.text.document import UnformattedDocument
from .Rect import Rect
from enum import Enum, auto
from .Camera import LeftBottomCamera
from pyglet.shapes import Rectangle
from pyglet.window.key import ESCAPE, UP, DOWN
from pyglet.event import EVENT_HANDLED, EventDispatcher
from core.graphics import BatchItem
from pyglet.graphics import Group, Batch
from core.tools.ShaderGroup import ScissorGroup, CameraGroup

DURATION = 5000
TEXT_SIZE = 24
TEXT_FONT = 'Verdana'
TEXT_COLOR = (255, 255, 255, 255)
TRANSPARENCY = 100
WORK_AREA = [0, 0, 0.5, 1]
WORK_AREA_PAD = 16
WORK_AREA_COLOR = (64, 64, 64, TRANSPARENCY)
MESSAGE_GAP = 8
ENTRY_PAD = 6
CARET_COLOR = TEXT_COLOR


import pyglet
pyglet.text.Label()

class TextToken(Enum):
    FONT_NAME = auto()
    FONT_SIZE = auto()
    WEIGHT = auto()
    ITALIC = auto()
    UNDERLINE = auto()
    COLOR = auto()
    BACKGROUND_COLOR = auto()
    STRETCH = auto()
    KERNING = auto()
    ENDL = auto()
    BIND = auto()
    TEXT = auto()
    
class ChatMessageBuilder:
    def __init__(self,
                 font_name: str=TEXT_FONT,
                 font_size: int=TEXT_SIZE,
                 weight: str='normal',
                 italic: bool | str = False,
                 stretch: bool | str = False,
                 color: tuple[int, int, int, int] | tuple[int, int, int] = TEXT_COLOR,
                 background_color: tuple[int, int, int, int] | tuple[int, int, int]=None,
                 ):
        self.gather = ["{wrap 'char'}{wrap 'word'}"]
        self.text_length = 0 
        self.current_token = None
        self.token_stack = []
        self.style_stack: Dict[TextToken, List] = {
            TextToken.FONT_NAME: [font_name],
            TextToken.FONT_SIZE: [font_size],
            TextToken.WEIGHT: [weight],
            TextToken.ITALIC: [italic],
            TextToken.COLOR: [color],
            TextToken.BACKGROUND_COLOR: [background_color],
            TextToken.STRETCH: [stretch],
            TextToken.KERNING: [0],
            TextToken.UNDERLINE: [None],
            TextToken.BIND: [None],
        }
        self.binds = []
        self._bind = None
        
        self.token_stack = [TextToken.FONT_NAME,
                            TextToken.FONT_SIZE,
                            TextToken.WEIGHT,
                            TextToken.ITALIC,
                            TextToken.COLOR,
                            TextToken.BACKGROUND_COLOR,
                            TextToken.STRETCH,
                            TextToken.KERNING,
                            TextToken.UNDERLINE,
                            ]
        for _ in range(len(self.token_stack)):
            self.end
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc, tb):
        self.end
    
    def __call__(self, *args, **kwds):
        value = args[0] if args else None
        
        match self.current_token:
            case TextToken.FONT_NAME:
                self.gather.append(f"{{font_name '{args[0]}'}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.FONT_SIZE:
                self.gather.append(f"{{font_size {args[0]}}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.WEIGHT:
                self.gather.append(f"{{weight '{args[0]}'}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.ITALIC:
                self.gather.append(f"{{italic {args[0]}}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.COLOR:
                self.gather.append(f"{{color {args[0]}}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.BACKGROUND_COLOR:
                self.gather.append(f"{{background_color {args[0]}}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.STRETCH:
                self.gather.append(f"{{stretch {args[0]}}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.KERNING:
                self.gather.append(f"{{kerning {args[0]}}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.UNDERLINE:
                self.gather.append(f"{{underline {args[0]}}}")
                self.style_stack[self.current_token].append(value)
            case TextToken.ENDL:
                self.gather.append('\n\n')
                self.text_length += 1
            case TextToken.BIND:
                if self._bind is None:
                    self._bind = [args[0], self.text_length]
                    
            case TextToken.TEXT:
                text = args[0]
                self.gather.append(text)
                self.text_length += len(text)
        
        if self.current_token is not None:
            if self.current_token not in [TextToken.TEXT, TextToken.ENDL]:
                self.token_stack.append(self.current_token)
            
        self.current_token = None
        return self
    
    @property
    def end(self):
        if not self.token_stack:
            return 
        end_token = self.token_stack.pop()
        style = self.style_stack[end_token]  

        if len(style) > 1:
            style.pop()
        value = style.pop() if len(style) > 1 else style[-1]
        
        match end_token:
            case TextToken.FONT_NAME:
                self.gather.append(f"{{font_name '{value}'}}")
            case TextToken.FONT_SIZE:
                self.gather.append(f"{{font_size {value}}}")
            case TextToken.WEIGHT:
                self.gather.append(f"{{weight '{value}'}}")
            case TextToken.ITALIC:
                self.gather.append(f"{{italic {value}}}")
            case TextToken.COLOR:
                self.gather.append(f"{{color {value}}}")
            case TextToken.BACKGROUND_COLOR:
                self.gather.append(f"{{background_color {value}}}")
            case TextToken.STRETCH:
                self.gather.append(f"{{stretch {value}}}")
            case TextToken.KERNING:
                self.gather.append(f"{{kerning {value}}}")
            case TextToken.UNDERLINE:
                self.gather.append(f"{{underline {value}}}")
            case TextToken.BIND:
                if self._bind is not None:
                    self._bind.append(self.text_length)
                    self.binds.append(self._bind)
                    self._bind = None

        return self
    
    def compile(self):
        return [
            ''.join(self.gather),
            self.binds
        ]
    @property
    def font_name(self):
        self.current_token = TextToken.FONT_NAME
        return self
    @property
    def font_size(self):
        self.current_token = TextToken.FONT_SIZE
        return self
    @property
    def weight(self):
        self.current_token = TextToken.WEIGHT
        return self
    @property
    def italic(self):
        self.current_token = TextToken.ITALIC
        return self
    @property
    def color(self):
        self.current_token = TextToken.COLOR
        return self
    @property
    def background_color(self):
        self.current_token = TextToken.BACKGROUND_COLOR
        return self
    @property
    def stretch(self):
        self.current_token = TextToken.STRETCH
        return self
    @property
    def kerning(self):
        self.current_token = TextToken.KERNING
        return self
    @property
    def underline(self):
        self.current_token = TextToken.UNDERLINE
        return self
    @property
    def endl(self):
        self.current_token = TextToken.ENDL
        return self
    @property
    def bind(self):
        self.current_token = TextToken.BIND
        return self
    @property   
    def text(self):
        self.current_token = TextToken.TEXT
        return self

# class ChatMessageParser:
#     def parse(self, raw_text: str):
#         return ChatMessageBuilder().text(raw_text).compile()

import re
from typing import Tuple, Optional, List

import re
from typing import Tuple, Optional, List

class ChatMessageParser:
    def __init__(self):
        # Регулярные выражения для различных Markdown элементов
        self.patterns = [
            # Экранированные символы: \*, \_, \#, \[, \], \(, \), \\, \=
            (r'^\\([*_#\[\]()\\=])', self._handle_escape),
            
            # Жирный курсив: ***текст***
            (r'^\*\*\*(.+?)\*\*\*', self._handle_bold_italic),
            
            # Жирный: **текст**
            (r'^\*\*(.+?)\*\*', self._handle_bold),
            
            # Курсив: *текст*
            (r'^\*(.+?)\*', self._handle_italic),
            
            # Подчеркнутый: __текст__
            (r'^__(.+?)__', self._handle_underline),
            
            # Фон: ==текст==
            (r'^==(.+?)==', self._handle_background),
            
            # Цвет: {#RRGGBB}текст
            (r'^\{#([0-9A-Fa-f]{6})\}([^{}\n]*)', self._handle_color),
            
            # Бинд: [текст](имя_бинта)
            (r'^\[([^\]]+)\]\(([^)]+)\)', self._handle_bind),
            
            # Перенос строки: \\
            (r'^\\\\', self._handle_endl),
        ]
        
        # Символы, которые могут быть началом тега
        self.special_chars = set('*_#[]()\\={')
    
    def parse(self, raw_text: str) -> Tuple[str, List]:
        """
        Парсит Markdown текст и возвращает команды для ChatMessageBuilder
        """
        builder = ChatMessageBuilder()
        pos = 0
        length = len(raw_text)
        last_pos = -1
        
        while pos < length:
            # Защита от бесконечного цикла
            if pos == last_pos:
                # Если застряли на месте, добавляем оставшийся текст как есть
                if pos < length:
                    self._add_text_safe(builder, raw_text[pos:])
                break
            last_pos = pos
            
            matched = False
            
            # Проверяем, не является ли текущий символ началом тега
            if raw_text[pos] in self.special_chars:
                # Пробуем все паттерны
                for pattern, handler in self.patterns:
                    match = re.match(pattern, raw_text[pos:])
                    if match:
                        try:
                            # Вызываем обработчик
                            if handler(match, builder):
                                pos += len(match.group(0))
                                matched = True
                            else:
                                # Если обработчик вернул False, добавляем символ как текст
                                self._add_text_safe(builder, raw_text[pos])
                                pos += 1
                                matched = True
                            break
                        except Exception as e:
                            # Если обработка не удалась, добавляем символ как текст
                            self._add_text_safe(builder, raw_text[pos])
                            pos += 1
                            matched = True
                            break
            
            # Если ни один паттерн не подошел или символ не специальный
            if not matched:
                # Ищем следующий потенциальный спецсимвол
                next_pos = pos
                while next_pos < length and raw_text[next_pos] not in self.special_chars:
                    next_pos += 1
                
                if next_pos > pos:
                    # Нашли обычный текст
                    text = raw_text[pos:next_pos]
                    self._add_text_safe(builder, text)
                    pos = next_pos
                else:
                    # Это спецсимвол, но ни один паттерн не сработал - добавляем как текст
                    self._add_text_safe(builder, raw_text[pos])
                    pos += 1
        
        return builder.compile()
    
    def _add_text_safe(self, builder, text):
        """Безопасное добавление текста"""
        if text:  # Проверяем, что текст не пустой
            builder.text(text)
    
    def _handle_escape(self, match, builder):
        """Обработка экранированных символов"""
        self._add_text_safe(builder, match.group(1))
        return True
    
    def _handle_bold_italic(self, match, builder):
        """Обработка жирного курсива"""
        content = match.group(1)
        if content:
            builder.weight('bold').italic(True)
            self._add_text_safe(builder, content)
            builder.end.end
        return True
    
    def _handle_bold(self, match, builder):
        """Обработка жирного текста"""
        content = match.group(1)
        if content:
            builder.weight('bold')
            self._add_text_safe(builder, content)
            builder.end
        return True
    
    def _handle_italic(self, match, builder):
        """Обработка курсива"""
        content = match.group(1)
        if content:
            builder.italic(True)
            self._add_text_safe(builder, content)
            builder.end
        return True
    
    def _handle_underline(self, match, builder):
        """Обработка подчеркнутого текста"""
        content = match.group(1)
        if content:
            builder.underline(TEXT_COLOR)
            self._add_text_safe(builder, content)
            builder.end
        return True
    
    def _handle_background(self, match, builder):
        """Обработка фона"""
        content = match.group(1)
        if content:
            builder.background_color((255, 255, 0, 100))
            self._add_text_safe(builder, content)
            builder.end
        return True
    
    def _handle_color(self, match, builder):
        """Обработка цветного текста"""
        try:
            hex_color = match.group(1)
            text = match.group(2)
            
            # Валидация hex-цвета
            if len(hex_color) == 6 and all(c in '0123456789ABCDEFabcdef' for c in hex_color):
                # Конвертируем hex в RGB
                rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4)) + (255,)
                builder.color(rgb)
                if text:
                    self._add_text_safe(builder, text)
                builder.end
            else:
                # Если цвет некорректный, выводим как обычный текст
                self._add_text_safe(builder, '{#' + hex_color + '}')
                if text:
                    self._add_text_safe(builder, text)
        except Exception:
            # В случае любой ошибки, выводим как обычный текст
            self._add_text_safe(builder, match.group(0))
        return True
    
    def _handle_bind(self, match, builder):
        """Обработка бинда"""
        text = match.group(1)
        bind_name = match.group(2)
        if text:
            builder.bind(bind_name)
            self._add_text_safe(builder, text)
            builder.end
        return True
    
    def _handle_endl(self, match, builder):
        """Обработка переноса строки"""
        builder.endl()
        return True


def parse_markdown(text: str) -> Tuple[str, List]:
    """
    Удобная функция для парсинга Markdown в формат чата
    """
    if not text:  # Обработка пустого текста
        builder = ChatMessageBuilder()
        return builder.compile()
    
    parser = ChatMessageParser()
    try:
        return parser.parse(text)
    except Exception as e:
        # В случае критической ошибки, возвращаем текст как есть
        builder = ChatMessageBuilder()
        builder.text(text)
        return builder.compile()

class ChatMessage:
    def __init__(self, text: str, y: float, width: float, binds=None, recv_time: float=0, batch=None, group=None):
        self.batch = batch or BatchItem()
        self.group = group or Group() 
        self.document = decode_attributed(text)
        self.layout = IncrementalTextLayout(self.document, 0, y, 0, width, 0, multiline=True, batch=batch, group=self.group)
        self.binds = binds
       
        self.height = self.layout.content_height
        self.layout.height = self.height
        self.y = y - self.height
        self.layout.y = self.y
       
        self.recv_time = recv_time
    
    def is_new(self, time):
        return (time - self.recv_time) < (DURATION / 1000)
    
    def hit(self, x, y):
        """Проверка на бинды"""
    
    def resize(self, new_width, new_y):
        self.layout.width = new_width
        self.height = self.layout.content_height
        self.layout.height = self.height
        self.y = new_y - self.height
        self.layout.y = self.y
        return self.y
    
    def draw(self):
        self.layout.draw()

    def clip(self, work_bottom, work_top):
        msg_bottom = self.y
        msg_top = msg_bottom + self.height
        
        bottom = max(work_bottom, msg_bottom)
        top = min(work_top, msg_top)
        
        if bottom > top:
            return False
        return True



class ChatState(Enum):
    DISABLED = auto()
    CLOSED = auto()
    OPENED = auto()

class IChatState:
    _state_name: ChatState
    
    def __init__(self, master: "Chat"):
        self.master = master
    
    def open(self, insert_text: str=""):
        """Открытие чата"""

    def write(self, text_message: str=''):
        """Записать сообщение в чат"""
    
    def close(self):
        """Закрыть чат"""

    def draw(self):
        """Нарисовать всё связаное с чатом"""
    
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        """Обработка прокрутки колесиком мыши"""
        
    def get_visible_messages(self):
        """Возвращает сообщения, которые физически будет видно""" 
        
    def on_key_press(self, symbol, modifiers):
        return None

    def on_mouse_press(self, x: int, y: int, buttons: int, modifiers: int) -> None:
        return None
    
    def on_text(self, text: str) -> None:
        return None

    def on_text_motion(self, motion: int) -> None:
        return None

    def on_text_motion_select(self, motion: int) -> None:
        return None
    
    def on_mouse_drag(self, x: int, y: int, dx: int, dy: int, buttons: int, modifiers: int) -> None:
        return None
    
    def update(self, dt):
        pass
    
class ClosedChat(IChatState):
    _state_name = ChatState.CLOSED
    
    def update(self, dt):
        self.master.timer += dt
        self.master.show_messages(self.get_last_y())

        visible_message = self.get_visible_messages()
        if visible_message:
            self.master.scissor_group.area = tuple(map(int, self.master.message_area))
            self.master.message_rect.visible = True
            first: ChatMessage = visible_message[-1]
            last: ChatMessage = visible_message[0]
            self.master.message_rect.height = min(self.master.message_area.height, (first.y + first.height) - last.y)
        else:
            self.master.message_rect.height = 0

    
    def draw(self):
        self.update(0)
        self.master.batch_temp.draw()
    
    def get_visible_messages(self):
        reversed_message_iterator = reversed(self.master.new_messages)
        garther = []

        sum_height = 0
        begin = False
        
        for msg in reversed_message_iterator:
            if not msg.is_new(self.master.timer):
                self.master.new_messages.remove(msg)
                msg.layout.delete()
                continue
            sum_height += msg.height
            garther.append(msg)
            if sum_height > self.master.message_area.height:
                break
            
        return garther
    
    def get_last_y(self):
        return self.master.new_messages[-1].y if self.master.new_messages else 0

    
    def write(self, text_message = ''):
        text, binds = self.master.parser.parse(text_message)
        self.master.send(text, binds)
        self.close()
    
    def open(self, insert_text: str=""):
        self.master.state = OpenedChat(self.master)
        if insert_text:
            self.master.enter_document.insert_text(0, insert_text)
          
        # Кастыль для активации курсора
        self.master.caret.position = len(insert_text)
        self.master.on_text('X')
        self.master.caret.on_text_motion(65288)
        
        self.master.message_rect.batch = self.master.batch
        self.master.batch.visible = True      
        
class OpenedChat(IChatState):
    _state_name = ChatState.OPENED 
    
    def draw(self):
        self.update(0)
        self.master.batch.draw()
            
    def update(self, dt):
        self.master.show_messages(self.master.get_last_y())

        visible_message = self.get_visible_messages()
        if visible_message:
            self.master.scissor_group.area = tuple(map(int, self.master.message_area))
            first: ChatMessage = visible_message[-1]
            last: ChatMessage = visible_message[0]
            self.master.message_rect.height = min(self.master.message_area.height, (first.y + first.height) - last.y)
    
    def write(self, text_message = ''):
        text_message = text_message.strip()
        if not text_message:
            return

        if text_message.startswith('/'):
            self.master.dispatch_event('on_chat_slash_command', text_message)
            self.close()
            return
        text, binds = self.master.parser.parse(text_message)
        self.master.send(text, binds)
        self.close()
        
    def close(self):
        self.master.state = ClosedChat(self.master)
        self.master.caret.visible = False
        self.master.enter_document.text = ''
        
        self.master.batch.visible = False 
        self.master.message_rect.batch = self.master.batch_temp
        self.master.history.disactive()
        
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        if (x, y) in self.master.message_rect:
            self.master.scroll_to_top() if scroll_y > 0 else self.master.scroll_to_bottom()
            return True
        return False


    def get_visible_messages(self):
        reversed_message_iterator = reversed(self.master.messages)
        garther = []

        work_bottom = self.master.get_last_y() + self.master.scroll_lvl
        work_top = work_bottom + self.master.message_area.height
        
        begin = False
        
        for msg in reversed_message_iterator:
            current = msg.clip(work_bottom, work_top)
            if current:
                begin = current
                garther.append(msg)
                w, h = self.master.window.size
            else:
                if begin:
                    break
        return garther
    
    def on_key_press(self, symbol, modifiers):
        if symbol == ESCAPE:
            self.close()
        elif symbol == UP:
            self.master.history.up()
            self.replace_entry()
        elif symbol == DOWN:
            self.master.history.down()
            self.replace_entry()

        return EVENT_HANDLED

    def replace_entry(self):
        self.master.enter_document.text = ''
        self.master.caret.on_text(self.master.history.get())

    def on_mouse_press(self, x: int, y: int, buttons: int, modifiers: int) -> None:
        if (x, y) in self.master.enter_rect:
            self.master.caret.on_mouse_press(x, y, buttons, modifiers)
        # Так же нужно обработать бинды
        return EVENT_HANDLED
    
    def on_text(self, text: str) -> None:
        if text in ('\r', '\n'):
            if not self.master.enter_document.text:
                return EVENT_HANDLED
            try:
                text_message = self.master.enter_layout.document.text.strip()
                self.master.history.add(text_message)
                self.write(text_message)
            except Exception as er:
                self.write(f'Произошла ошибка: {{color (200, 50, 50, 255)}}{er}')
            self.master.enter_document.text = ''
        else:
            self.master.caret.on_text(text)
        return EVENT_HANDLED
    
    def on_text_motion(self, motion: int) -> None:
        self.master.caret.on_text_motion(motion)
        return EVENT_HANDLED
    
    def on_text_motion_select(self, motion: int) -> None:
        self.master.caret.on_text_motion_select(motion)
        return EVENT_HANDLED
        
    def on_mouse_drag(self, x: int, y: int, dx: int, dy: int, buttons: int, modifiers: int) -> None:
        if (x, y) in self.master.enter_rect:
            self.master.caret.on_mouse_drag(x, y, dx, dy, buttons, modifiers)
        return EVENT_HANDLED
                
class ChatEnter:
    """Поле ввода сообщения"""

class MsgHistory:
    def __init__(self):
        self.history = list()
        self.ptr = 0
    
    def up(self):
        self.ptr += 1
        self.ptr %= len(self.history)

    def down(self):
        self.ptr += 1
        self.ptr %= len(self.history)

    def get(self):
        return self.history[-self.ptr - 1]
    
    def add(self, text):
        if self.history and (self.history[-1] == text):
            return
            
        self.history.append(text)

    def active(self, temp):
        self.ptr = 0

    def disactive(self):
        self.ptr = -1

class Chat(EventDispatcher):
    state: IChatState
    camera: LeftBottomCamera
    window: Rect
    work_area: Rect
    entry_area: Rect
    message_area: Rect
    timer: float
    
    def __init__(self, window: Rect, batch=None, hide_batch=None):
        self.window = window
        self.camera = LeftBottomCamera(window)
        self.camera_group = CameraGroup(camera=self.camera)
        self.scissor_group = ScissorGroup(self.camera_group)
        self.state = OpenedChat(self)
        self.messages: List[ChatMessage] = []
        self.new_messages: List[ChatMessage] = []
        self.parser = ChatMessageParser()
        self.timer = 0
        self.batch = batch or BatchItem()
        self.batch_temp = hide_batch or BatchItem() # XXX потому что криво работат visible на текст
                
        self.enter_document = UnformattedDocument()
        self.enter_document.set_style(0, 0, {'color': TEXT_COLOR, 'font_size': TEXT_SIZE, 'font_name': TEXT_FONT})
        font = self.enter_document.get_font()
        self.font_height = font.ascent - font.descent
        self.history = MsgHistory()

        self.update_work_areas()
        self.enter_rect = Rectangle(*self.enter_area, color=WORK_AREA_COLOR, batch=self.batch)
        self.message_rect = Rectangle(*self.message_area.position, self.message_area.width, 0, color=WORK_AREA_COLOR, batch=self.batch)
        
        self.enter_layout = IncrementalTextLayout(self.enter_document, self.enter_area.x + ENTRY_PAD, self.enter_area.y + ENTRY_PAD, 
                                                  0, self.enter_area.width - ENTRY_PAD*2, self.font_height, batch=self.batch)
        self.caret = Caret(self.enter_layout, color=CARET_COLOR, batch=self.batch)
        self.scroll_lvl = 0
        self.close()
        
    def update_work_areas(self):
        width, height = self.window.size
        self.work_area = Rect.from_sides(
            left=WORK_AREA[0] * width + WORK_AREA_PAD,
            bottom=WORK_AREA[1] * height + WORK_AREA_PAD,
            right=WORK_AREA[2] * width - WORK_AREA_PAD,
            top=WORK_AREA[3] * height - WORK_AREA_PAD
        )
        
        self.enter_area = Rect.from_pos_size(
            position=self.work_area.position,
            size=[self.work_area.width, self.font_height+ENTRY_PAD*2]
        )
        
        self.message_area = Rect.from_sides(
            left=self.work_area.left,
            bottom=self.enter_area.top + WORK_AREA_PAD,
            right=self.work_area.right,
            top=self.work_area.top
        )
    def on_resize(self, width, height):
        self.update_work_areas()
        *position, width, height = self.enter_area
        self.enter_rect.position = position
        self.enter_rect.width = width
        self.enter_rect.height = height
        
        position, width, height = self.message_area.position, self.message_area.width, max(0, -self.get_last_y()-MESSAGE_GAP)
        self.message_rect.position = position
        self.message_rect.width = width
        self.message_rect.height = height
        
        new_width = self.work_area.width - ENTRY_PAD
        new_y = 0
        for msg in self.messages:
            new_y = msg.resize(new_width, new_y)
            new_y -= MESSAGE_GAP
        new_y = 0
        for msg in self.new_messages:
            new_y = msg.resize(new_width, new_y)
            new_y -= MESSAGE_GAP
        
        
    def show_messages(self, y_last_message):
        self.camera.focus(-self.message_area.x - ENTRY_PAD, -self.message_area.y + y_last_message + self.scroll_lvl)
    
    def scissor(self, draw: list): # XXX
        pyglet.gl.glEnable(pyglet.gl.GL_SCISSOR_TEST)
        pyglet.gl.glScissor(*map(int, self.message_area))
        
        for msg in draw:
            msg.draw()
            
        pyglet.gl.glDisable(pyglet.gl.GL_SCISSOR_TEST)
    
    def get_last_y(self):
        return self.messages[-1].y if self.messages else 0
    
    def get_last_y_new(self):
         return self.new_messages[-1].y if self.new_messages else 0
    
    def draw(self):
        return self.state.draw()
    
    def write(self, text_message = ''):
        return self.state.write(text_message)
    
    def open(self, insert_text = ""):
        return self.state.open(insert_text)
    
    def close(self):
        return self.state.close()
    
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        return self.state.on_mouse_scroll(x, y, scroll_x, scroll_y)
    
    def scroll_to_bottom(self):
        self.scroll_lvl = max(0, self.scroll_lvl - self.font_height)
    
    def scroll_to_top(self):
        self.scroll_lvl = min(-self.get_last_y()-self.message_rect.height-MESSAGE_GAP, self.scroll_lvl + self.font_height)
        
    def on_key_press(self, symbol, modifiers):
        return self.state.on_key_press(symbol, modifiers)
    
    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        return self.state.on_mouse_drag(x, y, dx, dy, buttons, modifiers)
    
    def on_mouse_press(self, x, y, buttons, modifiers):
        return self.state.on_mouse_press(x, y, buttons, modifiers)
    
    def on_text(self, text):
        return self.state.on_text(text)
    
    def on_text_motion(self, motion):
        return self.state.on_text_motion(motion)
    
    def on_text_motion_select(self, motion):
        return self.state.on_text_motion_select(motion)
    
    def update(self, dt):
        return self.state.update(dt)
    
    def on_chat_slash_command(self, raw_text: str):
        print(raw_text)
    
    def send(self, message_text: str, binds: List = None):
        binds = binds or []
        msg = ChatMessage(message_text, self.get_last_y() - MESSAGE_GAP, self.work_area.width - ENTRY_PAD, binds=binds, recv_time=self.timer, batch=self.batch, group=self.scissor_group)
        self.messages.append(msg)
        self.new_messages.append(ChatMessage(message_text, self.get_last_y_new() - MESSAGE_GAP, self.work_area.width - ENTRY_PAD, binds=binds, recv_time=self.timer, batch=self.batch_temp, group=self.scissor_group))
    
Chat.register_event_type('on_chat_slash_command')


if __name__ == "__main__":
    # Тест 1: Пустой текст
    print("Тест 1 (пустой текст):", parse_markdown(""))

    # Тест 2: Текст без спецсимволов
    print("Тест 2 (простой текст):", parse_markdown("Простой текст без форматирования"))

    # Тест 3: Текст с экранированием в начале
    print("Тест 3 (экранирование):", parse_markdown("\\*звездочка\\* и \\\\ перенос"))

    # Тест 4: Цветной текст
    print("Тест 4 (цвет):", parse_markdown("{#FF0000}красный текст"))

    # Тест 5: Цветной текст с пустым содержимым
    print("Тест 5 (цвет пустой):", parse_markdown("{#FF0000}"))

    # Тест 6: Бинд с пустым текстом
    print("Тест 6 (бинт пустой):", parse_markdown("[](test)"))

    # Тест 7: Смешанное форматирование
    print("Тест 7 (смешанное):", parse_markdown("**жирный** и *курсив*"))

    # Тест 8: Незакрытые теги
    print("Тест 8 (незакрытые):", parse_markdown("**незакрытый тег"))

    # Тест 9: Спецсимволы в начале
    print("Тест 9 (спецсимволы):", parse_markdown("***test***"))

    # Тест 10: Комбинация всего
    print("Тест 10 (комбо):", parse_markdown("Текст с **жирным**, *курсивом* и {#00FF00}зеленым цветом"))