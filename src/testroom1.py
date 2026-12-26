from core.Camera import ControllableCamera, CameraConfigs, MIDDLE,RIGHT
from pyglet.shapes import Rectangle, Box
from core.scene import Scene
from core.tools.logger import core_log
from src.core.other_storage import Storage
from game.App import InputHandler, App
from core.App import App
from game.MainBackground import MainBackground, TileGrid
from pyglet import resource
from pathlib import Path
from pyglet.graphics import Batch
from pyglet.sprite import Sprite
from pyglet import gl
import pyglet
from core.chat import ChatMessage, ChatMessageBuilder, Chat
pyglet.event
LOREM = "Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Aenean commodo ligula eget dolor. Aenean massa. Cum sociis natoque penatibus et magnis dis parturient montes, nascetur ridiculus mus. Donec quam felis, ultricies nec, pellentesque eu, pretium quis, sem. Nulla consequat massa quis enim. Donec pede justo, fringilla vel, aliquet nec, vulputate eget, arcu. In enim justo, rhoncus ut, imperdiet a, venenatis vitae, justo. Nullam dictum felis eu pede mollis pretium. Integer tincidunt. Cras dapibus. Vivamus elementum semper nisi. Aenean vulputate eleifend tellus. Aenean leo ligula, porttitor eu, consequat vitae, eleifend ac, enim. Aliquam lorem ante, dapibus in, viverra quis, feugiat a, tellus. Phasellus viverra nulla ut metus varius laoreet. Quisque rutrum. Aenean imperdiet. Etiam ultricies nisi vel augue. Curabitur ullamcorper ultricies nisi. Nam eget dui. Etiam rhoncus. Maecenas tempus, tellus eget condimentum rhoncus, sem quam semper libero, sit amet adipis"
from pyglet.clock import schedule_once
from gui.widgetwithlayout import *
from gui.ResizeableBox import ResizeableBox

PAD = 15
SCALE = .5

def get_box(win):
    return [
    PAD,
    PAD,
    int(win.width*SCALE-PAD*2),
    int(win.height-PAD*2)
    ]


def get_msg_1():
    root = ChatMessageBuilder()

    with root.weight('bold') as _:
        with _.color((255,0,0,255)):
            _.text("Admin")
        _.text(": ")
    root.text("Успешно вызван триггер чата ")
    with root.italic(True) as _:
        with _.weight('bold'):
            _.text("1")
    return root.compile()
        
class Game(App):
    def setup(self):
        SCALE = 50
        gl.glClearColor(0.2, 0.2, 0.2, 1.0)
        
        #self.set_minimum_size(12*SCALE, 5*SCALE)
        self.chat = Chat(self)
        self.camera = ControllableCamera(self, move_key=MIDDLE|RIGHT)
        self.bg_batch = Batch()
        
        self.rect = ResizeableBox(0,0,self.width,self.height,)
        self.rect.push_handlers(self)
        self.chat.push_handlers(self)
        
        self.storage = Storage()
        self.scene = s = Scene(self)

        for h in reversed([self.chat, self.camera, self.scene]):
            self.push_handlers(h)
        
        self.board = Box(*get_box(self), thickness=2, color=(255,0,0))

        assets_path = str(Path(__file__).resolve().parent.parent / 'assets')
        resource.path = [assets_path]
        
        dbg_tex = texture= resource.texture('graphics/dbg1test.png')
        
        dbg = MainBackground(dbg_tex, self.bg_batch)
        bg = self.storage.get_var('__default_background')
        bg.set(dbg)
        
        self.grad = pyglet.shapes.Rectangle(0,0,50,300,(255-10,10,10))
        self.mask = pyglet.shapes.Circle(0,0,25,None,(10,10,245)) 
        
        self.batch =Batch()
        self.grid = TileGrid(64.0,8, self.bg_batch)

        text, self.bind_area = ChatMessageBuilder()\
            .weight('bold').color([255,0,0,255])\
            .text("Admin")\
            .end.text(": ").end\
            .text("Hello, "*10) \
            .bind('test').color([0,255,0,255])\
            .text("world")\
            .end.end.text("!")\
            .compile()
        
#        self.msg = ChatMessage(text, [PAD]*2, self.width / 2)
        # self.chat.write(text)
        # self.chat.write(text)
        # self.chat.write(text)
        # text, self.bind_area = ChatMessageBuilder()\
        #     .text(LOREM).compile()
        # self.chat.write(text)
        self.setup_ui()

    def on_box_resize(self, rect):
        self.setup_ui()
                
    def setup_ui(self):
        # Создаем главный контейнер на весь экран с отступами
        W, H = self.rect.rect.size 
        
        main_menu = FlexLayout(
            None, [], box=BoxModel(
                sizing=Sizing(
                    width=FIXED(W * 0.9),
                    height=FIXED(H * 0.9)
                ),
                padding=Padding(
                    top=20,
                    right=20,
                    bottom=20,
                    left=20
                ),
                position=Position(W*0.05 + self.rect.rect.x, H*0.05 + self.rect.rect.y)
            ),
            axis=Axis.TOP_TO_BOTTOM,
            justify=Justify.START,
            align=Align.START
        )
        
        # Верхняя панель с заголовком (фиксированной высоты)
        header_panel = FlexLayout(
            main_menu,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(),
                    height=FIXED(80)
                ),
                padding=Padding(
                    top=10,
                    right=20,
                    bottom=10,
                    left=20
                ),
                margine=Margine(bottom=20)
            ),
            axis=Axis.LEFT_TO_RIGHT,
            justify=Justify.BETWEEN,
            align=Align.CENTER
        )
        
        # Логотип в заголовке
        logo = FlexLayout(
            header_panel,
            box=BoxModel(
                sizing=Sizing(
                    width=FIXED(150),
                    height=GROW()
                ),
                padding=Padding(
                    top=10,
                    right=10,
                    bottom=10,
                    left=10
                )
            )
        )
        
        # Заголовок
        title = FlexLayout(
            header_panel,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(min=100, max=400),
                    height=GROW()
                ),
                padding=Padding(
                    top=10,
                    right=10,
                    bottom=10,
                    left=10
                ),
                margine=Margine(left=10, right=10)
            )
        )
        
        # Кнопки профиля в заголовке
        profile_buttons = FlexLayout(
            header_panel,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(200),
                    height=GROW()
                ),
                padding=Padding(
                    top=10,
                    right=10,
                    bottom=10,
                    left=10
                )
            ),
            axis=Axis.LEFT_TO_RIGHT,
            justify=Justify.EVENLY
        )
        
        # Кнопка 1 в профиле
        profile_btn1 = FlexLayout(
            profile_buttons,
            box=BoxModel(
                sizing=Sizing(
                    width=FIXED(60),
                    height=GROW(max=50)
                ),
                margine=Margine(right=5)
            )
        )
        
        # Кнопка 2 в профиле
        profile_btn2 = FlexLayout(
            profile_buttons,
            box=BoxModel(
                sizing=Sizing(
                    width=FIXED(60),
                    height=GROW(max=50)
                ),
                margine=Margine(left=5)
            )
        )
        
        # Основной контент (горизонтальный ряд)
        content_row = FlexLayout(
            main_menu,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(),
                    height=GROW()
                )
            ),
            axis=Axis.LEFT_TO_RIGHT,
            justify=Justify.START,
            align=Align.START
        )
        
        # Левая боковая панель (навигация)
        sidebar = FlexLayout(
            content_row,
            box=BoxModel(
                sizing=Sizing(
                    width=FIXED(200),
                    height=GROW()
                ),
                padding=Padding(
                    top=15,
                    right=10,
                    bottom=15,
                    left=10
                ),
                margine=Margine(right=20)
            ),
            axis=Axis.TOP_TO_BOTTOM,
            justify=Justify.START,
            align=Align.START
        )
        
        # Элементы навигации
        nav_items = []
        for i in range(4):
            nav_item = FlexLayout(
                sidebar,
                box=BoxModel(
                    sizing=Sizing(
                        width=GROW(),
                        height=FIXED(50)
                    ),
                    padding=Padding(
                    top=10,
                    right=10,
                    bottom=10,
                    left=10
                ),
                    margine=Margine(bottom=10 if i < 3 else 0)
                )
            )
            nav_items.append(nav_item)
        
        # Центральная область контента
        content_area = FlexLayout(
            content_row,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(),
                    height=GROW()
                ),
                padding=Padding(
                    top=15,
                    right=15,
                    bottom=15,
                    left=15
                )
            ),
            axis=Axis.TOP_TO_BOTTOM,
            justify=Justify.START,
            align=Align.START
        )
        
        # Верхний ряд карточек
        cards_row1 = FlexLayout(
            content_area,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(),
                    height=FIT()
                ),
                margine=Margine(bottom=20)
            ),
            axis=Axis.LEFT_TO_RIGHT,
            justify=Justify.BETWEEN,
            align=Align.START
        )
        
        # Карточки в первом ряду (разные размеры)
        cards_row1_items = []
        card_sizes = [GROW(fract=1), GROW(fract=2), GROW(fract=1)]
        for i, size in enumerate(card_sizes):
            card = FlexLayout(
                cards_row1,
                box=BoxModel(
                    sizing=Sizing(
                        width=size,
                        height=FIXED(150)
                    ),
                    padding=Padding(
                    top=15,
                    right=15,
                    bottom=15,
                    left=15
                ),
                    margine=Margine(right=10 if i < 2 else 0)
                )
            )
            cards_row1_items.append(card)
            
            # Внутренние элементы карточки
            card_title = FlexLayout(
                card,
                box=BoxModel(
                    sizing=Sizing(
                        width=GROW(),
                        height=FIT()
                    ),
                    padding=Padding(bottom=10)
                )
            )
            
            card_content = FlexLayout(
                card,
                box=BoxModel(
                    sizing=Sizing(
                        width=GROW(),
                        height=GROW()
                    )
                )
            )
        
        # Нижний ряд карточек
        cards_row2 = FlexLayout(
            content_area,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(),
                    height=FIT()
                )
            ),
            axis=Axis.LEFT_TO_RIGHT,
            justify=Justify.EVENLY,
            align=Align.CENTER
        )
        
        # Карточки во втором ряду (равные размеры)
        cards_row2_items = []
        for i in range(3):
            card = FlexLayout(
                cards_row2,
                box=BoxModel(
                    sizing=Sizing(
                        width=FIXED(180),
                        height=FIT()
                    ),
                    padding=Padding(
                    top=10,
                    right=10,
                    bottom=10,
                    left=10
                )
                )
            )
            cards_row2_items.append(card)
            
            # Внутренние элементы карточки
            card_image = FlexLayout(
                card,
                box=BoxModel(
                    sizing=Sizing(
                        width=GROW(),
                        height=FIXED(100)
                    ),
                    margine=Margine(bottom=10)
                )
            )
            
            card_text = FlexLayout(
                card,
                box=BoxModel(
                    sizing=Sizing(
                        width=GROW(),
                        height=FIT()
                    )
                )
            )
        
        # Правая боковая панель (статистика)
        right_sidebar = FlexLayout(
            content_row,
            box=BoxModel(
                sizing=Sizing(
                    width=FIXED(250),
                    height=GROW()
                ),
                padding=Padding(
                    top=15,
                    right=15,
                    bottom=15,
                    left=15
                ),
                margine=Margine(left=20)
            ),
            axis=Axis.TOP_TO_BOTTOM,
            justify=Justify.START,
            align=Align.START
        )
        
        # Виджеты статистики
        stat_widgets = []
        for i in range(3):
            widget = FlexLayout(
                right_sidebar,
                box=BoxModel(
                    sizing=Sizing(
                        width=GROW(),
                        height=FIT()
                    ),
                    padding=Padding(
                    top=10,
                    right=10,
                    bottom=10,
                    left=10
                ),
                    margine=Margine(bottom=15 if i < 2 else 0)
                )
            )
            stat_widgets.append(widget)
            
            # Заголовок виджета
            widget_title = FlexLayout(
                widget,
                box=BoxModel(
                    sizing=Sizing(
                        width=GROW(),
                        height=FIT()
                    ),
                    margine=Margine(bottom=8)
                )
            )
            
            # Значение виджета
            widget_value = FlexLayout(
                widget,
                box=BoxModel(
                    sizing=Sizing(
                        width=GROW(),
                        height=FIXED(40)
                    )
                )
            )
        
        # Собираем иерархию
        header_panel.children.extend([logo, title, profile_buttons])
        profile_buttons.children.extend([profile_btn1, profile_btn2])
        
        sidebar.children.extend(nav_items)
        
        cards_row1.children.extend(cards_row1_items)
        cards_row2.children.extend(cards_row2_items)
        
        right_sidebar.children.extend(stat_widgets)
        
        content_row.children.extend([sidebar, content_area, right_sidebar])
        main_menu.children.extend([header_panel, content_row])
        
        # Выполняем layout
        place(main_menu)
        
        # Создаем панели для визуализации
        panels = []
        
        def add_panel(layout, color, text: str = ""):
            r,g,b,a = color
            color = (r,g,b,255//2)
            text=text
            panel = Panel(layout.box, color=color, batch=self.batch, text=text)
            panel.render()
            panels.append(panel)

        # Основные контейнеры разными цветами
        add_panel(main_menu, (100, 100, 100, 50), "Главное меню")  # Серый полупрозрачный

        add_panel(header_panel, (70, 130, 180, 80), "Шапка сайта")
        add_panel(logo, (255, 215, 0, 80), "Логотип")  # Золотой
        add_panel(title, (255, 182, 193, 80), "Заголовок")  # Light pink
        add_panel(profile_buttons, (144, 238, 144, 80), "Блок профиля")  # Light green
        add_panel(profile_btn1, (255, 99, 71, 80), "Кнопка входа")  # Tomato
        add_panel(profile_btn2, (255, 99, 71, 80), "Кнопка регистрации")  # Tomato

        add_panel(content_row, (255, 228, 196, 50), "Основной контент")  # Bisque

        add_panel(sidebar, (176, 224, 230, 80), "Боковая панель")  # Powder blue
        for i, nav_item in enumerate(nav_items):
            add_panel(nav_item, (135, 206, 235, 80 - i*10), f"Навигация {i+1}")  # Sky blue variations

        add_panel(content_area, (255, 250, 205, 50), "Область контента")  # Lemon chiffon

        add_panel(cards_row1, (255, 228, 225, 60), "Первый ряд карточек")  # Misty rose
        for i, card in enumerate(cards_row1_items):
            add_panel(card, (255, 182, 193, 70), f"Карточка {i+1}")
            # Внутренние элементы карточек
            for j, child in enumerate(card.children):
                add_panel(child, (255, 160, 122, 80), f"Элемент {i+1}.{j+1}")  # Light salmon

        add_panel(cards_row2, (230, 230, 250, 60), "Второй ряд карточек")  # Lavender
        for i, card in enumerate(cards_row2_items):
            add_panel(card, (216, 191, 216, 70), f"Карточка {i+4}")
            # Внутренние элементы карточек
            for j, child in enumerate(card.children):
                add_panel(child, (221, 160, 221, 80), f"Элемент {i+4}.{j+1}")  # Plum

        add_panel(right_sidebar, (255, 239, 213, 60), "Правая боковая панель")  # Papaya whip
        for i, widget in enumerate(stat_widgets):
            add_panel(widget, (255, 218, 185, 70), f"Виджет {i+1}")  # Peach puff
            # Внутренние элементы виджетов
            for j, child in enumerate(widget.children):
                add_panel(child, (255, 228, 181, 80), f"Элемент виджета {i+1}.{j+1}")  # Moccasin
        
        # Выводим размеры для отладки
        print("=== РАЗМЕРЫ ЭЛЕМЕНТОВ ===")
        print(f"Main menu: {main_menu.box.sizing.width.value} x {main_menu.box.sizing.height.value}")
        print(f"Header: {header_panel.box.sizing.width.value} x {header_panel.box.sizing.height.value}")
        print(f"Logo: {logo.box.sizing.width.value} x {logo.box.sizing.height.value}")
        print(f"Title: {title.box.sizing.width.value} x {title.box.sizing.height.value}")
        print(f"Profile area: {profile_buttons.box.sizing.width.value} x {profile_buttons.box.sizing.height.value}")
        print(f"Content row: {content_row.box.sizing.width.value} x {content_row.box.sizing.height.value}")
        print(f"Sidebar: {sidebar.box.sizing.width.value} x {sidebar.box.sizing.height.value}")
        print(f"Content area: {content_area.box.sizing.width.value} x {content_area.box.sizing.height.value}")
        print(f"Right sidebar: {right_sidebar.box.sizing.width.value} x {right_sidebar.box.sizing.height.value}")
        
        # Позиции для проверки
        print(f"\n=== ПОЗИЦИИ ===")
        print(f"Main menu position: ({main_menu.box.position.x}, {main_menu.box.position.y})")
        print(f"Header position: ({header_panel.box.position.x}, {header_panel.box.position.y})")
        print(f"Logo position: ({logo.box.position.x}, {logo.box.position.y})")
        self.panels = panels    
        return panels
    
        
    def _setup_ui1(self):
        W, H = self.size
        
        all = FlexLayout(
            None, [], box=BoxModel(
                sizing=Sizing(
                    width=FIXED(W*.5),
                    height=FIT()
                ),
                padding=Padding(
                    top=30,
                    right=30,
                    bottom=30,
                    left=30
                ),
            )
        )
        
        tit = FlexLayout(all,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(),
                    height=FIT(min=80)
                ),
                margine=Margine(
                    bottom=20
                )
            ) 
        )
        
        wrap = FlexLayout(
            all,box=BoxModel(
                sizing=Sizing(
                    width=GROW(),
                    height=GROW()
                ),
        ))
        
        
        menu = FlexLayout(
            wrap, [], box=BoxModel(
                sizing=Sizing(
                    width=GROW(value=400),
                    height=GROW(value=500)
                ),
                padding=Padding(
                    top=30,
                    right=30,
                    bottom=30,
                    left=30
                ),
                position=Position(self.size[0]/2,self.size[1]/2),
            ),
        )
        wrap.children.extend([space(GROW(), GROW()), menu])
        
        
        
        btn1 = FlexLayout(menu,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(min=100),
                    height=FIXED(100)
                ),
                margine=Margine(
                    bottom=0,
                    left=0,
                    top=0,
                    right=0
                )
            ) 
        )
        btn2 = FlexLayout(menu,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(min=100),
                    height=FIXED(100)
                ),
                margine=Margine(
                    bottom=0,
                    left=0,
                    top=0,
                    right=0
                )
            )
        )
        btn3 = FlexLayout(menu,
            box=BoxModel(
                sizing=Sizing(
                    width=GROW(min=100),
                    height=FIXED(100)
                ),
                margine=Margine(
                    bottom=0,
                    left=0,
                    top=0,
                    right=0
                )
            ) 
        )
        menu.children.extend([btn1, space(None, FIXED(10)), btn2,space(None, FIXED(10)), btn3])
        all.children.extend([tit,menu])
        
        place(all)
        self.panel12 = Panel(all.box, color=(100,100,100,100), batch=self.batch, text="Обёртка")
        self.panel13 = Panel(tit.box, color=(10,10,250,100), batch=self.batch, text="Заголовок")
        
        self.panel1 = Panel(menu.box, color=(250,10,10,100), batch=self.batch, text="Меню")
        self.panel2 = Panel(btn1.box, color=(10,250,10,100), batch=self.batch, text="Кнопка 1")
        self.panel3 = Panel(btn2.box, color=(10,250,250,100), batch=self.batch, text="Кнопка 2")
        self.panel4 = Panel(btn3.box, color=(250,250,10,100), batch=self.batch, text="Кнопка 3")
        
        
        self.panel12.render()
        self.panel13.render()
        self.panel1.render()
        self.panel2.render()
        self.panel3.render()
        self.panel4.render()
        
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        #self.chat.on_mouse_scroll(x,y,scroll_x,scroll_y)
        pass
    

    def on_chat_slash_command(self, text):
        cmd: str = text[1:]
        if cmd.startswith('test Chat'):
            _, _, num = cmd.split()
            match int(num):
                case 1:
                    self.chat.send(*get_msg_1())
                case 2:
                    pass
        if cmd.startswith('devmod'):
            self.chat.write("Выдан режим разработчика")
            
        if cmd.startswith('lorem'):
            _, count = cmd.split()
            count = int(count)
            self.chat.write(LOREM[:count])
            
    def on_draw(self):
        super().on_draw()
        with self.camera:
            self.bg_batch.draw()
            self.rect.draw()
            
        # self.board.draw()
            self.batch.draw()
        self.chat.draw()
        # self.msg.draw()
    
    def on_mouse_motion(self, x, y, dx, dy):
        self.mask.position = self.camera.screen_to_world(x,y)


    def on_resize(self, width, height):
        self.storage.get('__default_background').on_resize(width, height)
        # self.chat.on_resize()
        self.grid._update_uniforms(width,height)
        self.camera.on_resize(width, height)
        self.setup_ui()
        return super().on_resize(width, height)
    
    def loop(self, dt):
        self.chat.update(dt)
    
    def schedule(self, task):
        schedule_once(lambda *a: task(), 0)
    
    def on_key_press(self, symbol, modifiers):
        if symbol == pyglet.window.key.T:
            self.schedule(self.chat.open)
        elif symbol == pyglet.window.key.SLASH:
            self.schedule(lambda:self.chat.open('/'))
        return super().on_key_press(symbol, modifiers)
    
    def on_mouse_press(self, x, y, button, modifiers):        
        # line = self.msg.layout.get_line_from_point(x, y)
        # # self._layout.set_selection(0, 0)
        
        # position = self.msg.layout.get_position_on_line(line, x)
        # xy = self.msg.layout.get_point_from_position(position, line)
        
        # t, s, e = self.bind_area[-1]
        # if s <= position < e:
        #     print(f"ВЫЗВАН {t}")
        x,y = self.camera.screen_to_world(x,y)
        
        self.rect.on_mouse_press(x,y,button,modifiers)
        return
