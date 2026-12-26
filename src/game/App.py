from pathlib import Path

from pyglet.window.key import KeyStateHandler
from pyglet.window.mouse import MouseStateHandler
from pyglet import resource

from core.App import App as _App
from core.storage import Storage
from core.scene import Scene
from core.chat import Chat
from core.HotKeyManager import HotKeyManager
from core.tools.logger import game_log
from core.graphics import DrawManager
from core.Animator import Animator

from game.MainBackground import MainBackground
from game.scene.boot_scene import BootScene

from core.tools.common import *

class InputHandler:
    key: KeyStateHandler
    mouse: MouseStateHandler

    def __init__(self):
        key = KeyStateHandler()
        mouse = MouseStateHandler()

from enum import Enum, auto

class Layer:
    MAIN_BACKGROUND = -100
    CHAT = 100
    
class App(_App):
    def pre_setup(self):
        from pyglet.gl import glClearColor
        glClearColor(0.4,0.5,0.6,1)
        SCALE = 50
        self.set_minimum_size(12*SCALE, 5*SCALE)
    
    def load_project_path(self):
        project_path = str(Path(__file__).absolute().parent.parent.parent)
        game_log.debug('Путь проекта = "%s"', project_path)
        resource.path.append(project_path)
    
    def setup_systems(self):
        game_log.debug('Загружаем системы проекта')
        self.batch_manager = DrawManager()
        self.animator = Animator()
        self.input = InputHandler()
        self.storage = Storage()
        self.chat = Chat(self, self.batch_manager.create(Layer.CHAT), self.batch_manager.create(Layer.CHAT))
        self.hot_key_manager = HotKeyManager()
        self.scene = self.load_start_scene() 
    
    def load_start_scene(self):
        return Scene(self)
    
    def setup_background(self):
        texture = resource.texture('graphics/dbg1test.png')
        main_bg = MainBackground(texture, self.batch_manager.create(Layer.MAIN_BACKGROUND))
        self.storage.set({'__default_background': main_bg})
        main_bg._update_uniforms(*self.size)
    
    def push_handlers_for_systems(self):
        pass
    
    def setup_scene(self):
        self.scene = BootScene(self)
    
    def on_draw(self):
        super().on_draw()
        self.batch_manager.draw()
    
    def setup(self):
        self.pre_setup()
        self.load_project_path()
        self.setup_systems()
        self.setup_background()
        self.push_handlers_for_systems()
        self.setup_scene()
        self.post_setup()
        
    def post_setup(self):
        batch = self.batch_manager.create()
        from game.MainBackground import FogEffect
        # self.fog = FogEffect((5,5,5,255),(20,20,20,255), batch)
        
    def loop(self, dt):
        self.scene.update(dt)
