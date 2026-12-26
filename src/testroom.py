from core.Camera import ControllableCamera, CameraConfigs, SubCamera
from pyglet.shapes import Rectangle, Box, Circle
from core.scene import Scene
from core.tools.logger import core_log
from core.other_storage import Storage
from game.App import InputHandler, App
from core.App import App
from pyglet import resource
from pathlib import Path
from pyglet.graphics import Batch
from pyglet.sprite import Sprite
from pyglet import gl
from gui.ui_event import WidgetEvent
import pyglet
from pyglet.text import Label

from core.chat import ChatMessage, ChatMessageBuilder, Chat
pyglet.event
LOREM = "Lorem ipsum dolor sit amet, consectetuer adipiscing elit. Aenean commodo ligula eget dolor. Aenean massa. Cum sociis natoque penatibus et magnis dis parturient montes, nascetur ridiculus mus. Donec quam felis, ultricies nec, pellentesque eu, pretium quis, sem. Nulla consequat massa quis enim. Donec pede justo, fringilla vel, aliquet nec, vulputate eget, arcu. In enim justo, rhoncus ut, imperdiet a, venenatis vitae, justo. Nullam dictum felis eu pede mollis pretium. Integer tincidunt. Cras dapibus. Vivamus elementum semper nisi. Aenean vulputate eleifend tellus. Aenean leo ligula, porttitor eu, consequat vitae, eleifend ac, enim. Aliquam lorem ante, dapibus in, viverra quis, feugiat a, tellus. Phasellus viverra nulla ut metus varius laoreet. Quisque rutrum. Aenean imperdiet. Etiam ultricies nisi vel augue. Curabitur ullamcorper ultricies nisi. Nam eget dui. Etiam rhoncus. Maecenas tempus, tellus eget condimentum rhoncus, sem quam semper libero, sit amet adipis"
from pyglet.clock import schedule_once
from core.tile_world import TileWorld
from core.Rect import Rect
from core.HotKeyManager import HotKeyManager, HotKey, VALID_MODIFIERS
from TCGlogic.TCGBoard import *
# from TCGlogic.TCGCell import asset_manager
from core.tools.ShaderGroup import *
from pyglet.window import FPSDisplay
from math import sin, cos, pi
from pyglet.math import Vec3
from pyglet.gl import *

from core.tools.common import trc
print = trc(__file__)

from random import random

from core.Animator import Animator, Animation, Easing, CombinedEasing

from core.Camera import ControllableCamera, CameraConfigs, MIDDLE,RIGHT
from pyglet.shapes import Rectangle, Box
from core.tools.logger import core_log
from core.other_storage import Storage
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

from gui.ResizeableBox import ResizeableBox
from pyglet.shapes import RoundedRectangle
from game.Electric_effect import Area, Sphere
from pyglet.graphics import Group
from game.App import _App
from TCGlogic.TCGCell import SpriteWithLighting


import tcg
from tcg.game import Game as TCGGame
from tcg.context import Context as _Ctx
from tcg.level import Loader, BuilderRCTL 
from tcg.board import Board
from tcg.rule import Rules
from tcg.players import PlayersManager, Player
from tcg.cell import asset_manager


from game.actor import Player as PlayerActor

PAD = 15
SCALE = .5

from dataclasses import dataclass

def frange(start, stop, step):
    while start <= stop:
        yield start
        start += step

def bloom(rad, func, gap):
    yield [0, 0, 255] # Сам объект
    d = rad * 2 / gap
    for dx in frange(-rad, rad, gap):
        for dy in frange(-rad, rad, gap):
            yield [dx, dy, func(dx, dy, rad)]

def bloom(rad, func, gap):
    yield [0, 0, 255] # Сам объект


chat_msg = []

class SourceLight:
    SLS =  10
    x: float
    y: float
    light: 'Light'
    SLH = 20
    def __init__(self, x, y, color, light, batch):

        self.x, self.y = x, y 
        self.r = []
        self.color = color
        for dx, dy, t in bloom(5, lambda dx, dy, rad :  255 - max(0, min(255, int(Vec2(dx, dy).length() / rad  * 255))), 1):
            r, g, b, *a= color
            global chat_msg
            chat_msg.append(f'{dx} {dy} {t} \\ ')
            self.r.append(
            Circle(x+dx, y+dy, self.SLS, color=(r,g,b, t >> 1), batch=batch)
            )
        self.light = light
    
    def update(self):
        self.light.position = (self.x, self.y, self.SLH)
        for rect in self.r:
            rect: Rectangle
            rect.position = self.x, self.y 
            rect.color = self.color

        self.light.color = self.color

def hue(t):
    # t from 0 to 1
    # Convert hue to degrees (0-360)
    h = t * 360
    
    # S = 1, V = 1 (fully saturated and bright)
    s = 1.0
    v = 1.0
    
    # HSV to RGB conversion
    c = v * s  # chroma
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c
    
    # Determine RGB components based on hue sector
    if 0 <= h < 60:
        r, g, b = c, x, 0
    elif 60 <= h < 120:
        r, g, b = x, c, 0
    elif 120 <= h < 180:
        r, g, b = 0, c, x
    elif 180 <= h < 240:
        r, g, b = 0, x, c
    elif 240 <= h < 300:
        r, g, b = x, 0, c
    else:  # 300 <= h < 360
        r, g, b = c, 0, x
    
    # Add the m value and convert to 0-255 range
    r = int((r + m) * 255)
    g = int((g + m) * 255)
    b = int((b + m) * 255)
    
    return (r, g, b)

from gui.widget import Panel, Text, Button, Space, Slider, CheckBox, ProgressBar, TextCtrl
from gui.ui_scene import Root
from gui.style import StyleManager, Selector

def render_main_menu(vw, vh, batch):
    from game.gui_styles import style
    from gui.parser import SceneConstructor
    
    root = Root(vw, vh, style, batch)
    path = Path(__file__ ).parent.parent.absolute() / 'assets/gui_scene/testroom.xml'
    SceneConstructor(root).load(str(path))
    print(path)
    root.render()
    
    return root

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

def get_players(count):
    from TCGlogic.TCGCell import Energy
    from random import shuffle
    p = [Energy.P1,
            Energy.P2,
            Energy.P3,
            Energy.P4,
            Energy.P5,
            Energy.P6,
            Energy.P7,
            Energy.P8,
            ]
    shuffle(p)
    return p[:count]
null = None

SCHEME = {
    "meta": {
        "version": "0.0.2",
        "name": "",
        "creation_time": 1775593093.8425632,
        "description": "",
        "author": null,
        "modes": [
            3
        ],
        "property": null
    },
    "scheme": {
        "scanfmt": "ROW COL TC\\ CI0 CI1 TL",
        "cells": "-1 -1 0 -1 1 0 1 1 0 1 -1 0 -1 -2 0 -2 -1 0 -2 1 0 -1 2 0 1 2 0 2 1 0 2 -1 0 1 -2 0 -2 -2 0 -2 2 0 2 2 0 2 -2 0 -1 -3 0 -3 -1 0 -3 1 0 -1 3 0 1 3 0 3 1 0 3 -1 0 1 -3 0 -2 -3 0 -3 -2 0 -3 2 0 -2 3 0 2 3 0 3 2 0 3 -2 0 2 -3 0 -1 -4 0 -4 -1 0 -4 1 0 -1 4 0 1 4 0 4 1 0 4 -1 0 1 -4 0 -3 -3 0 -3 3 0 3 3 0 3 -3 0 -2 -4 0 -4 -2 0 -4 2 0 -2 4 0 2 4 0 4 2 0 4 -2 0 2 -4 0 -1 -5 0 -5 -1 0 -5 1 0 -1 5 0 1 5 0 5 1 0 5 -1 0 1 -5 0 -2 -5 0 -5 -2 0 -5 2 0 -2 5 0 2 5 0 5 2 0 5 -2 0 2 -5 0",
        "links": "0 4 2 0 5 2 1 6 2 1 7 2 2 8 2 2 9 2 3 10 2 3 11 2 4 16 2 4 11 2 4 12 2 5 17 2 5 12 2 5 6 2 6 18 2 6 13 2 7 8 2 7 19 2 7 13 2 8 20 2 8 14 2 9 10 2 9 21 2 9 14 2 10 22 2 10 15 2 11 15 2 11 23 2 12 24 2 12 25 2 13 26 2 13 27 2 14 28 2 14 29 2 15 30 2 15 31 2 16 24 2 16 32 2 16 40 2 17 40 2 17 33 2 17 25 2 18 41 2 18 26 2 18 34 2 19 41 2 19 27 2 19 35 2 20 42 2 20 28 2 20 36 2 21 42 2 21 37 2 21 29 2 22 43 2 22 38 2 22 30 2 23 43 2 23 31 2 23 39 2 24 40 2 24 44 2 25 40 2 25 45 2 26 41 2 26 46 2 27 41 2 27 47 2 28 48 2 28 42 2 29 49 2 29 42 2 30 50 2 30 43 2 31 51 2 31 43 2 32 44 2 32 52 2 32 39 2 33 34 2 33 45 2 33 53 2 34 46 2 34 54 2 35 36 2 35 55 2 35 47 2 36 48 2 36 56 2 37 49 2 37 38 2 37 57 2 38 50 2 38 58 2 39 51 2 39 59 2 44 60 2 45 61 2 46 62 2 47 63 2 48 64 2 49 65 2 50 66 2 51 67 2 52 60 2 53 61 2 54 62 2 55 63 2 56 64 2 57 65 2 58 66 2 59 67 2"
    }
}

SCHEME = {
    "meta": {
        "version": "0.0.2",
        "name": "",
        "creation_time": 1775621141.2717614,
        "description": "",
        "author": null,
        "modes": [
            3
        ],
        "property": null
    },
    "scheme": {
        "scanfmt": "ROW COL TC\\ CI0 CI1 TL",
        "cells": "0 0 0 0 1 0 1 1 0 1 0 0 -1 0 0 0 2 0 2 1 0 1 -1 0",
        "links": "0 4 1 0 1 2 0 3 2 1 5 1 1 2 2 2 6 1 2 3 2 3 7 1"
    }
}

SCHEME = {
    "meta": {
        "version": "0.0.2",
        "name": "",
        "creation_time": 1776520889.552559,
        "description": "",
        "author": null,
        "modes": [
            3
        ],
        "property": null
    },
    "scheme": {
        "scanfmt": "COL ROW TC\\ CI1 CI0 TL",
        "cells": "0 0 0 1 0 0 0 -1 0 0 1 0 1 1 0 1 -1 0 -1 0 0 2 0 0 -1 1 0 2 -1 0 0 -2 0 0 2 0 1 2 0 1 -2 0 -1 2 0 2 -2 0",
        "links": "0 1 2 0 2 2 0 3 2 0 6 2 1 4 2 1 5 2 1 7 2 2 10 2 2 5 2 3 8 2 3 11 2 3 4 2 4 12 2 5 9 2 5 13 2 6 8 2 7 9 2 8 14 2 9 15 2 10 13 2 11 12 2 11 14 2 13 15 2"
    }
}

import json

LVL_NAME = '3x3'
LVL_NAME = 'lvl'
PLAYER_QUANTITY = 2
from pathlib import Path
lvl_path = Path(__file__).resolve().parent.parent.absolute()
with open(f'{str(lvl_path)}/levels/{LVL_NAME}.json', 'r', encoding='utf-8') as file:
    SCHEME = json.load(file)

PLAYERS = get_players(8)    
from pyglet.window.key import MOD_SHIFT, A, S, SPACE, _1, _2, _3
from pyglet.window import key

scale_light = 10**6
SELECT_HIT_ACTION = HotKey(_1)
SELECT_DRAIN_ACTION = HotKey(_2)
SELECT_SHIFT_ACTION = HotKey(_3)
OPEN_CHAT = HotKey(key.T)
OPEN_CHAT_WITH_SLASH = HotKey(key.SLASH)
RESTART = HotKey(key.R)
from core.graphics import ResourcePool, Visual, Material, Light, Geometry, Rect, Polygon, Circle as _Circle, Triangle, Line, ModifierVertex, Pool
class Game(_App):
    def setup(self):
        self.pre_setup()
        self.setup_batch()
        self.setup_system_comp()
        self.setup_menu()        
        self.setup_hk()
        self.load_materials()
        self.setup_light()
        self.setup_game()
        self.post_setup()
                
    def pre_setup(self):
        from pyglet.gl import glClearColor
        glClearColor(0.4,0.5,0.6,1)
        SCALE = 50
        self.set_minimum_size(12*SCALE, 5*SCALE)

    def setup_menu(self):
        from gui.ui_event import WIDGET_COMMIT, WidgetEvent
        self.menu = render_main_menu(*self.size, self.batch_menu)
        self.menu.bus.on(WIDGET_COMMIT)(self.on_commit)
        self.menu.master = self
        from game.const import DIALOG
        self.dialog = DIALOG
        self.dialog_step = 0
        self.dialog_progress = 0
        self.dialog_blink = []

    def post_setup(self):
        for h in reversed([self.chat, self.camera, self.hk, self.actor, self.menu.mouse, self.menu.key]):
            self.push_handlers(h)
        
        x, y, = self.camera.position
        x = x + self.width / 2
        y = y + self.height / 2
        self.on_mouse_motion(x,y,0,0)

    def setup_hk(self):
        self.hk = hk = HotKeyManager()
        hk.add(OPEN_CHAT, self.get_task(self.schedule, self.chat.open))
        hk.add(OPEN_CHAT_WITH_SLASH, self.get_task(self.schedule, lambda:self.chat.open('/')))
        hk.add(HotKey(A, MOD_SHIFT), self.test_trigger)
        hk.add(HotKey(S, MOD_SHIFT), lambda:self.test_trigger(1))
        hk.add(SELECT_HIT_ACTION, lambda:self.select_move_type(0))
        hk.add(SELECT_DRAIN_ACTION, lambda:self.select_move_type(1))
        hk.add(SELECT_SHIFT_ACTION, lambda:self.select_move_type(2))

    def select_move_type(self, x):
        name = ['hit', 'drain', 'shift'][x]
        self.move_type = x
        btn = self.menu.get_element(self.menu, name)
        if btn is not None:
            from gui.widget import Button
            btn: Button
            other = btn.parent    
            for c in other.children:
                c.view_rectangle.color = (10,10,10,130)
            btn.view_rectangle.color = (70,70,70,130)

    def setup_game(self):
        asset_manager.batch = self.cells_batch
        lvl = Loader().load(SCHEME)
        builder = BuilderRCTL()
        self.move_type = 0
        self.selected_cells = []
        self.tcg = TCGGame()
        ctx = _Ctx()
        self.tcg.context = ctx
        ctx.board = Board()
        ctx.game = self.tcg
        ctx.players = PlayersManager(ctx)
        ctx.rule = Rules()
        from tcg.history import History, HistoryTable
        ctx.history = History()
        ctx.animator = self.animator
        builder.attach(self.tcg.context.board)
        builder.scheme = lvl.scheme
        builder.start()
        builder.build()
        for i in range(1, PLAYER_QUANTITY+1):   
            p1 = Player(i)
            ctx.players.join(p1)
            from tcg.energy import Energy as pe
            p1.energy = pe(i+2)
            p1.ready()

        # ctx.players.start()
        from tcg.action import DumpState, LoadState
        self.start_game_position = DumpState(self, DumpState.ALL)
        self.tcg.action(self.start_game_position)
        from tcg.game import GameStateFinish
        # self.tcg.state.switch_state(GameStateFinish) # HACK для тренеровки
        self.block_hit_move = True
        from game.ai import Bot, AI, MoveableActor, Vision
        self.me, bot_p = Player(2), Player(1)
        # self.me, bot_p = Player(1), None
        # self.me, bot_p = None, None
        self.bot = Bot(MoveableActor((0, 1000,), 'Ученик', speed=250, img='graphics/actor.png'), AI(Vision(self.tcg)), bot_p)#Player(1))
        self.history_t = HistoryTable(ctx.history)
        from tcg.action import Start
        self.tcg.action(Start(self))
        self.history_t.init({'table':self.menu.get_element(self.menu, 'history'), 'names':{1:'Петя',2:'Ваня'}}) #,3:'Таня',
                                                                                        #    4:'Антон',5:'Борис',6:'Глеб',
                                                                                        #    7:'Дима',8:'Ева',}})
        
        
    def setup_batch(self):
        self.batch_menu = Batch()
        self.bg_batch = Batch()
        self.fg_batch = Batch()
        self.cells_batch = Batch()
        self.test_batch = Batch()
        self.gui_batch = Batch()
        self.light_batch = Batch()
        self.test_s = Batch()

    def setup_system_comp(self):
        self.camera = ControllableCamera(self,move_key=MIDDLE|RIGHT)
        self.camera.zoom_to(2)
        self.sphere = Sphere(0,0,100,int(100*1.25),[200,190,55,255])
        texture = resource.texture('graphics/dbg1test.png')
        self.dbg = MainBackground(texture, self.bg_batch)

        self.world = TileWorld(64, 8)
        self.grid_lines = TileGrid(64.0,8,  self.bg_batch)
        self.selected_tile = Rectangle(0,0,0,0,color=[255,255,255,127],batch=self.fg_batch)
        self.fps = FPSDisplay(self, color=(128,255,128))

        self.chat = Chat(self)
        self.chat.push_handlers(self)

        self.animator = Animator()
        
        assets_path = str(Path(__file__).resolve().parent.parent / 'assets')
        self.actor = PlayerActor((0,0),'Kell',speed=250, img='graphics/actor.png') 

        self.player = p = Rectangle(100,100,100,100,(255,0,0))
        p.anchor_position = [50, 50]

    def setup_experement(self, *args):
        head, tail = args
        match head:
            case 0:
                self.mask = Batch()
                r = StencilMaskReader()
                w = StencilMaskWriter()
                self.groups = [w, r]
                self.circl = Circle(0,0,50, group=w, batch=self.mask)
                self.rect1 = Rectangle(100,200, 100, 100, (240,10,10), group=r, batch=self.mask)
            case 1:
                self.rect = ResizeableBox(0,0,self.width,self.height,)
                self.rect.push_handlers(self)
            case 2:
                asset_manager.content_atlas.render("TEST")
                for i in range(100):
                    asset_manager.content_atlas.render(str(i))
                from string import ascii_uppercase
                for i in ascii_uppercase:
                    asset_manager.content_atlas.render(i)
                for i in [
                    '?','TEST','NaN', '+','*','#','%','!','$', '777', 'UwU'
                ]:
                    asset_manager.content_atlas.render(i)
            case 3:                
                self.wood = Visual(
                    material=self.material['wood'],
                    modifier=ModifierVertex(mapping=False),
                    geometry=Geometry(scale=(160, 160)),
                    batch=self.test_batch
                )
                self.wood._vertex_list.aNormal[:] = [ -0.5, -0.0, 40,
                                                    0.5, -0.0, 40,
                                                    0.5,  0.0, 40,
                                                    -0.5,  0.0, 40,]

        self.setup_experement(*tail)

    def setup_light(self):
        self.visual_pool: list[Visual] = []
        self.source_lights = []
        
        sq = Geometry(scale=self.size, shape=Rect(), translate=(00, 00,0), rotation=0, anchor=(0,0))
        self.test_s1 = self.bgg = Visual(
            self.material['wood'], sq,batch=self.test_s
        )
        self.test_s1._program['sunColor'] = [0.9]*3
        self.test_s1._program['sunDirection'] = [0.5,0.5,1]
        self.test_s1._program['ambientStrength'] = .2
        
        self.light = Light([100,100,100],[100, 100, 100], [0.2/scale_light,0.5/scale_light,1], program=self.test_s1._program)
        self.light.attenuation = [0.2/scale_light*1000,0.5/scale_light*100,1]
                
        self.actor_light = SourceLight(0, 0, (50,50,50,255), Light([-100,-100,20], [200, 50, 50], [0.2/scale_light,0.5/scale_light,1], program=self.test_s1._program), self.light_batch)
        self.source_lights.append(
            self.actor_light
        )

    def load_materials(self):
        self.material = dict()
        self.pool = ResourcePool()
        self.array = array = self.pool.new_array(1024,1024)

        material_name = [
            # 'metal',
            'metal_1',
            'wood',
            # 'brick',
            # 'grass'
        ]

        for mat in material_name:
            self.material[mat] = Material.auto_load_material(
                'graphics/', mat, 'png',
                 1024, self.pool, self.array)
        
    def on_commit(self, event: 'WidgetEvent'):  
        print("Получены данные от виджета на сцене")
        print("WIDGET_TYPE =", type(event.widget))
        print("VALUE =", event.value)
        print("ID =", event.widget._id)
        r, g, b = asset_manager.config.golden_color
        
        if isinstance(event.widget._id, str):
            if event.widget._id.startswith('commit-'):
                commit = int(event.widget._id.replace('commit-','',1))
                snapshots = self.history_t.snapshots[commit]
                from tcg.action import LoadState
                from tcg.game import GameStateReaction
                if self.history_t.current_button == commit:
                    pos = snapshots[0].position
                    self.tcg.action(LoadState(self, pos))
                    self.tcg.state.switch_state(GameStateReaction)
                else:
                    self.history_t.current_button = commit
                    pos = snapshots[1].position
                    self.tcg.action(LoadState(self, pos))
                    
        match event.widget._id:
            case 'r':
                r = int(event.value * 255)
            case 'g':
                g = int(event.value * 255)
            case 'b':
                b = int(event.value * 255)
            case 'next':
                for di_b in self.dialog_blink:
                    di_b.loop = False
                if not self.block_hit_move:
                    return
                self.dialog_step += 1
                self.dialog_progress = max(self.dialog_step, self.dialog_progress) 
                if self.dialog_step >= len(self.dialog):
                    self.dialog_step = len(self.dialog) - 1
                text = event.widget.parent.parent.children[0].children[0]
                content = self.dialog[self.dialog_step]
                if '%' in content:
                    content, a = content.split('%')
                    if self.dialog_progress == self.dialog_step:
                        self.interactive(a)
                text.update_text(content)
                self.menu.resize(*self.size) # HACK
            case 'cancel':
                for di_b in self.dialog_blink:
                    di_b.loop = False
                if not self.block_hit_move:
                    return
                self.dialog_step -= 1
                if self.dialog_step < 0:
                    self.dialog_step = 0
                text = event.widget.parent.parent.children[0].children[0]
                text: Text
                content = self.dialog[self.dialog_step]
                if '%' in content:
                    content, a = content.split('%')
                text.update_text(content)
                self.menu.resize(*self.size) # HACK
            case _ if event.widget._id in ['hit', 'drain', 'shift']:
                self.select_move_type(['hit', 'drain', 'shift'].index(event.widget._id))

        asset_manager.config.golden_color = (r, g, b)
        for c in self.tcg.context.board.buffer:
            try:
                from tcg.cell import CellModifier
                if c.model.modifier.have(CellModifier.GOLD):
                    c.view.hard_update()
            except:
                pass
        print((r, g, b))     

    def mark(self, x, y, r):
        from pyglet.shapes import Arc
        from tcg.resource_manager import asset_manager
        batch = asset_manager.batch
        group = asset_manager.EFFECT_GROUP2
        blink = Arc(
            x, y, r, None, 361, thickness=3, color=(250, 200, 10, 120), batch=batch, group=group
        )
        def fn(a):
            nonlocal blink
            print(f'произешел апдейт {a}')
            if (int(a * 2)) % 2:
                blink.visible = False
            else:
                blink.visible = True
            if a == 1:
                blink.delete()

        anim = Animation(
            start_value=0.0,
            end_value=1.0,
            duration=1,
            setter=fn,
            loop=True
        )
        self.dialog_blink.append(anim)
        self.animator.animate(anim)
    
    def interactive(self, text):
        mark = self.mark

        from tcg.game import GameStateCustom, GameStateFinish, GameStateWating, GamePhase, GameStateReaction
        from tcg.action import Hit
        match text:
            case 'markcell':
                mark(-32, -32, 32)
            case 'markdisplay':
                mark(-32, -32, 10)
            case 'awaithit':
                self.block_hit_move = False
                self.tcg.state.switch_state(GameStateCustom)
                self.tcg.context.players.next()
                self.tcg.state.PHASE = GamePhase.WATING
                def handler(action, state, default):
                    if isinstance(action, Hit):
                        default(action)
                        if self.tcg.state.PHASE == GamePhase.REACTION:
                            state.switch_state(GameStateFinish)
                            self.block_hit_move = True
                            return
                    default(action)
                self.tcg.state.action_handler(handler)
            case 'markarrow':
                mark(-16, -32, 8)
                mark(32, -32, 32)
            case 'load':
                from tcg.action import LoadPosition
                self.tcg.state.action(LoadPosition(self, [[1, 0],[4, 1],[4, 2],
                                                          [3, 2],[1, 0],[1, 0],
                                                          [3, 1],[1, 0],[1, 0],]))
            case 'markstab':
                mark(32, -32, 32)
                mark(32+16, -32, 8)
                mark(32-16, -32, 8)
                mark(32, -32+16, 8)
            case 'markreact':
                mark(-32, -32, 32)
                mark(-32+16, -32, 8)
                mark(-32, -32+16, 8)
            case 'reaction':
                self.tcg.state.switch_state(GameStateReaction)
                from tcg.action import Interrupt
                self.tcg.action(Interrupt(self))
            case 'markreact2':
                mark(32, -32, 32)
            case 'reaction2':
                from tcg.action import Interrupt
                self.tcg.state.switch_state(GameStateReaction)
                self.tcg.action(Interrupt(self))
            case 'awaithit2':
                self.block_hit_move = False
                from tcg.players import Player
                self.tcg.context.players.set_current(Player(2))
                self.tcg.state.switch_state(GameStateCustom)
                self.tcg.state.PHASE = GamePhase.WATING
                def handler(action, state, default):
                    if isinstance(action, Hit):
                        default(action)
                        if self.tcg.state.PHASE == GamePhase.REACTION:
                            self.block_hit_move = True

                            return
                    default(action)
                self.tcg.state.action_handler(handler)
            case 'awaithit3':
                self.block_hit_move = False
                from tcg.players import Player
                self.tcg.context.players.set_current(Player(2))
                from tcg.action import LoadPosition
                self.tcg.state.action(LoadPosition(self, [[3, 1],[5, 1],[3, 1],
                                                          [3, 1],[1, 0],[1, 0],
                                                          [4, 1],[5, 2],[1, 0],]))
                self.tcg.state.switch_state(GameStateCustom)
                self.tcg.state.PHASE = GamePhase.WATING
                def handler(action, state, default):
                    if isinstance(action, Hit):
                        cell = action.cell_var.get(self.tcg.context)
                        if cell is None or cell.position != (1,1):
                            return
                        default(action)
                        if self.tcg.state.PHASE == GamePhase.REACTION:
                            self.block_hit_move = True
                            return
                    default(action)
                self.tcg.state.action_handler(handler)
            case 'restart':
                self.block_hit_move = False
                from tcg.action import LoadState
                from tcg.players import Player
                self.tcg.action(LoadState(self, self.start_game_position))
                self.tcg.state.switch_state(GameStateWating)
                self.bot.actor.goto(0, 128)
                self.bot.wate_time = 0.5
                self.tcg.context.players.kick(Player(3))

    def walk_light(self):
        from random import randint
        light = Light([-100,-100,20], [200, 50, 50], [0.2/scale_light,0.5/scale_light,1], program=self.test_s1._program)
        
        offset = random()

        sx, ex = randint(-256, 256), randint(-256, 256)
        sy, ey = randint(-256, 256), randint(-256, 256)
        sl = SourceLight(sx, sy, light.color, light, self.light_batch)
        self.source_lights.append(
            sl
        )

        def fn(a):
            nonlocal sl
            x, y = a
            sl.x = x
            sl.y = y
            sl.update()

        def fn2(a):
            nonlocal sl, offset
            sl.color = hue((a + offset) % 1)
            sl.update()

        anim = Animation(
                start_value=[float(sx), float(sy)],
                end_value=[ex, ey],
                duration=2,
                setter=fn,
                ease=Easing.ease_in_out_sin, exit_value=[], loop=1
            )
        
        lgbt = Animation(
                start_value=0.0,
                end_value=1,
                duration=2,
                setter=fn2,
                exit_value=[], loop=1
            )

        self.animator.animate(anim)
        self.animator.animate(lgbt)
        
    def test_trigger(self, test=0):
        def fn(a):
            p, pos, rot, color, size = a
            self.player.position=pos
            self.player.rotation = rot
            self.player.color = color
            self.player.width = self.player.height = size
            if p in [0,1]:
                return
                anim.undo()
            
        def rot(a):
            self.player.rotation = a

        self.color = [
            [255,0,0],
            [0, 0, 255]
        ]

        anim = Animation(
                start_value=[0.,[100.,100.], 0., self.color[test], 100],
                end_value=[1.,[200*2,300*2], 360-90,[0,255,0], 120],
                duration=2,
                setter=fn,
                ease=Easing.reverse((Easing.ease_in_cubic)), exit_value=[],loop=1
            )
        self.animator.animate(
            anim, priority=test
            # Animation(
            #     self.player.rotation,self.player.rotation + 360,5,rot, loop=1,ease=Easing.ease_in_out_cubic
            # )
        )

    def show_select_tile(self, rect: Rect):
        if (self.selected_tile.position == rect.position) and \
           (self.selected_tile.width == rect.width) and \
           (self.selected_tile.height == rect.height):
            return
        self.selected_tile.position = rect.position
        self.selected_tile.width = rect.width
        self.selected_tile.height = rect.height

    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        return

    def get_pos(self, value: str, vert=False):
        try:
            print(self.actor.position)
            print(self.world_position)
            if value.startswith('~'):
                return self.actor.position[int(not vert)] // 64 + (int(value[1:]) if value[1:] else 0)
            if value.startswith('^'):
                return self.world_position[int(not vert)] // 64 + (int(value[1:]) if value[1:] else 0)
            return int(value)
        except Exception as er:
            return
        
    def ams_handler(self, *args):
        from tcg.editor import Editor
        from tcg.assembler import CellPosition
        from tcg.game import GameStateEdit
        opr, *opds = args
        opr:str = opr.upper()
        if not isinstance(self.tcg.state, GameStateEdit):
            return
        pos = self.get_pos
        match opr:
            case 'CRT':
                row, col, *tc = opds
                print(pos(row), pos(col,1))
                cell_type = int(tc[0]) if tc else 0
                self.tcg.state.editor.tool.safecreate(pos(row), pos(col,1), cell_type)
            case 'DEL':
                row, col = opds
                self.tcg.state.editor.tool.safedelete(CellPosition(pos(row), pos(col,1)))
            case 'SHOW':
                row, col, val = opds
                cell = self.tcg.context.board.map.select(pos(row), pos(col,1))
                if cell is not None:
                    cell.view.display_sensor(val)
            case 'LNK':
                row, col, row2, col2, = opds
                self.tcg.state.editor.tool.link(CellPosition(pos(row), pos(col,1)), CellPosition(pos(row2), pos(col2,1)))
            case 'ULNK':
                row, col, row2, col2, = opds
                self.tcg.state.editor.tool.unlink(CellPosition(pos(row), pos(col,1)), CellPosition(pos(row2), pos(col2,1)))
            case 'MDF':
                try:
                    row, col, code, prop = opds
                    cell = self.tcg.context.board.map.select(pos(row), pos(col,1))
                    self.tcg.state.editor.tool.modify(pos(row), pos(col,1), int(code), prop)
                except Exception as er:
                    import traceback 
                    print('Чё-то тут!', traceback.format_exc())
            case 'RPL':
                row, col, row2, col2, row3, col3, = opds
                from game import grid_shape
                past = []
                for x, y, t in grid_shape.rect(pos(row), pos(col,1), pos(row2), pos(col2,1)):
                    if self.tcg.state.editor.board.map.select(y-pos(row), x-pos(col,1)) is not None:
                        past.append((y-pos(row), x-pos(col,1)))
                for x, y, in past:
                    self.tcg.state.editor.tool.safecreate(y+row3, x+col2, 0)
            case 'DRW':
                from game import grid_shape
                k = len(opds)
                f = 0
                def _(x):
                    nonlocal f
                    f = not f
                    return pos(x, f)
                print(opds)
                
                opds = list(map(_, opds))
                print(opds)

                cell_type = 0
                if k == 3: 
                    print('Круг')
                    for x, y, t in grid_shape.circle(*opds):
                        print(x, y, t)
                        if not t:
                            continue
                        self.tcg.state.editor.tool.safecreate(y, x, cell_type)
                elif k == 4:
                    print('Прямоугольник')
                    for x, y, t in grid_shape.rect(*opds):
                        print(x, y, t)
                        if not t:
                            continue
                        self.tcg.state.editor.tool.safecreate(y, x, cell_type)
                elif k == 5: 
                    print('Рамка')
                    for x, y, t in grid_shape.frame(*opds):
                        print(x, y, t)
                        if not t:
                            continue
                        self.tcg.state.editor.tool.safecreate(y, x, cell_type)
                elif k == 6: 
                    print('Треугольник')
                    for x, y, t in grid_shape.triangle(*opds):
                        print(x, y, t)
                        if not t:
                            continue
                        self.tcg.state.editor.tool.safecreate(y, x, cell_type)
                    
            
    def on_chat_slash_command(self, text):
        cmd: str = text[1:]

        if cmd.startswith('edit begin'):
            from tcg.action import EditBoard
            self.tcg.action(EditBoard(None))
        
        if cmd.startswith('edit undo'):
            _, _, *k = cmd.split()
            for _ in range(int(k[0]) if k else 1):
                self.tcg.state.editor.undo()
        if cmd.startswith('edit redo'):
            _, _, *k = cmd.split()
            for _ in range(int(k[0]) if k else 1):
                self.tcg.state.editor.redo()
        if cmd.startswith('edit end'):
            from tcg.action import ResumGame
            self.tcg.action(ResumGame(None))
            
        if cmd.startswith('asm'):
            _, *args = cmd.split()
            return self.ams_handler(*args)

        def ping(x, y, t=0):
            x, y =  x // 64 * 64, y // 64 * 64
            match t:
                case 0:
                    self.mark(x, y, 48)
                case 1:
                    self.mark(x, y, 12)


        if cmd.startswith('ping'):
            _, *args = cmd.split()
            return ping(*args)
        
        if cmd.startswith('test Chat'):
            _, _, num = cmd.split()
            match int(num):
                case 1:
                    self.chat.send(*get_msg_1())
                case 2:
                    pass
        
        if cmd.startswith('tcg'):
            _, a, *f = cmd.split()
            if a == 'stop':
                from tcg.action import Interrupt
                self.tcg.action(Interrupt(
                    None 
                ))
        
        
        
        if cmd.startswith('hide cells'):
            for v in self.visual_pool:
                try:
                    v.hide()
                except Exception:
                    v.visible = False
        if cmd.startswith('devmod'):
            self.chat.write("Выдан режим разработчика")
        
        if cmd.startswith('update view'):
            for i in self.tcg.context.board.buffer:
                i.view.update()
            
        if cmd.startswith('lorem'):
            _, count = cmd.split()
            count = int(count)
            self.chat.write(LOREM[:count])

        if cmd.startswith('log'):
            self.chat.write(''.join(chat_msg))
        if cmd.startswith('test anim'):
            _, _, num = cmd.split()
            match int(num):
                case 1:
                    self.color[0][0] = 0
                case 2:
                    pass
        if cmd.startswith('redraw board'):
            for cell in self.tcg.context.board.buffer:
                cell.view.update()
        if cmd.startswith('tp'):
            _, x, y = cmd.split()
            self.actor.position = self.get_pos(x,1)*64,self.get_pos(y)*64
        if cmd.startswith('test light'):
            num = cmd[len('test light'):]
            num = int(num) if num else 1
            for i in range(num):
                self.walk_light()

    def on_draw(self):
        super().on_draw()
        
        with self.camera:
            
            # self.bg_batch.draw()
            self.test_s.draw()
            #self.test.draw()
            # for i in self.units:
                # i: Sprite
                # i.draw()
            
            
            #self.mask.draw()
            # self.fg_batch.draw()
            # for anim in self.elect:
            #     anim.draw()
                #self.sphere.draw()
            # with SubCamera(self,) as cam:
                # print(cam.current_projection)
                # 
            # with SubCamera(self,position=(100, 100)) as cam:
                # print(cam.current_projection)
            self.cells_batch.draw()
            self.light_batch.draw()
            # self.test_batch.draw()
            # self.rect.draw()
            self.actor.draw()
            self.bot.actor.draw()
            
            # asset_manager.content_atlas.test.blit(512, 0)
            
            gl.glClearStencil(0)
            gl.glClear(gl.GL_STENCIL_BUFFER_BIT)
            
            glEnable(GL_STENCIL_TEST)
            
            i = 0
            
            gl.glEnable(gl.GL_STENCIL_TEST)
            gl.glClear(gl.GL_STENCIL_BUFFER_BIT)
            
            #gl.glStencilFunc(gl.GL_ALWAYS, 1, 0xFF)
            gl.glStencilOp(gl.GL_KEEP, gl.GL_KEEP, gl.GL_INCR_WRAP)
            gl.glStencilFunc(gl.GL_NOTEQUAL, 1, 0xFF)
            
            # ss
            
            gl.glDisable(gl.GL_STENCIL_TEST)
            
            # for i in self.p_obj:
            #     i.draw()
            #self.p_batch.draw()

       # self.gui_batch.draw()
        self.batch_menu.draw()
        self.chat.draw()
        # RoundedRectangle(100, 100, 100, 15, 7.5).draw()
        # self.fps.draw()
            

    def on_resize(self, width, height):
        self.camera.on_resize(width, height)
        self.update_background()
        self.menu.resize(width, height)
        self.grid_lines.on_resize(width, height)
        return super().on_resize(width, height)
    
    def update_background(self):
        zoom = self.camera.zoom
        x, y = self.camera.position
        width, height = self.size
        x -= width/2
        y -= height/2
        remap = 4 
        self.bgg.tileing = width/1024 * remap, height/1024 * remap
        self.bgg.offset = x * remap, y * remap
        self.bgg.scale = width, height        
        self.bgg.position = x, y

    def on_box_resize(self, rect):
        #setup_ui(self)
        self.wood = Visual(
            material=self.material['wood'],
            modifier=ModifierVertex(mapping=True),
            geometry=Geometry(scale=(rect.width, rect.height), translate=(rect.x, rect.y, 0)),
            batch=self.test_batch
        )
        self.wood._vertex_list.aNormal[:] = [ -0.5, -0.5, 4096,
                                               0.5, -0.5, 4096,
                                               0.5,  0.5, 4096,
                                              -0.5,  0.5, 4096,]


    def loop(self, dt):
        #print(dt, ' <> ', self.TPS)
        self.chat.update(dt)
        self.menu.update(dt)
        self.tcg.update(dt)
        self.light.color = self.get_my_player().energy.get_color()
        try:
            self.light.update()
            from tcg.action import Hover
            self.tcg.action(Hover(
                self.get_my_player(),
                *self.world_position
            ))
        except Exception as er:
            self.chat.send(str(er))
        
        self.animator.update(dt)
        self.sphere.vertex_list.delete()
        self.sphere = Sphere(*self.world_position,10,int(10*1.25),self.get_my_player().energy.get_color(), asset_manager.batch, asset_manager.PARTICLE_GROUP2)
        self.sphere.update(dt +  random() * 1000)
        
        cx, cy = self.camera.position
        self.test_s1._program['viewPosition'] = cx, cy, 100
        self.update_background()
        self.actor.update(dt)
        self.actor.update_effect(dt)
        self.actor_light.x, self.actor_light.y = self.actor.position
        self.light.update()
        self.actor_light.update()
        self.actor_light.r[0].visible = False
        if self.history_t != len(self.tcg.context.history.records):
            self.update_history()
        
        self.bot.update(dt)
        
        for l in self.source_lights:
            l.light.update()

    def update_history(self):
        return self.history_t.update()
        self.history_t = len(self.tcg.context.history.records)
        
        
    
    def schedule(self, task):
        schedule_once(lambda *a: task(), 0)

    def get_task(self, task, *args, **kwargs):
        return lambda : task(*args, **kwargs)

    def on_key_press(self, symbol, modifiers):
        return super().on_key_press(symbol, modifiers)
    
    def on_key_release(self, symbol, modifiers):
        return

    def on_mouse_leave(self, x, y):
        self.selected_tile.visible = False
    
    def on_mouse_enter(self, x, y):
        self.selected_tile.visible = True
    
    def on_mouse_motion(self, x, y, dx, dy):
        wx, wy = self.camera.screen_to_world(x, y)
        try:
            self.circl.position = wx, wy
        except:
            pass
        self.world_position = (wx, wy)
        
        self.schedule(lambda:self.show_select_tile(self.world.point_to_rect(wx,wy)))
        x, y = self.camera.screen_to_world(x,y) 
        self.light.position = (x,y,100)
        
    def get_my_player(self):
        ctx = self.tcg.context
        try:
            return ctx.players.players.get(self.me) or ctx.players.current()
        except Exception as er:
            return ctx.players.current()
        
    def on_mouse_press(self, x, y, button, modifiers):
        x, y = self.camera.screen_to_world(x,y) 
        try:
            from tcg.action import Hit, Drain, Shift
            from tcg.assembler import CellPosition
            ctx = self.tcg.context
            if self.block_hit_move and not self.me:
                return
            action = None
            match self.move_type:
                case 0:
                    action = Hit(
                            self.get_my_player(),
                            CellPosition(
                                int(y // 64), int(x // 64)
                            )
                        )
                case 1:
                    action = Drain(
                            self.get_my_player(),
                            CellPosition(
                                int(y // 64), int(x // 64)
                            )
                        ) 
                case 2:
                    if self.selected_cells:
                        self.selected_cells.clear()
                    else:
                        self.selected_cells.append(
                            CellPosition(
                                int(y // 64), int(x // 64)
                            )
                        )
            if action:                          
                ctx.game.action(
                    action
                )
        except Exception as er: 
            core_log.error(er)
            raise er    
        
        try:
            self.rect.on_mouse_press(x,y,button,modifiers)
        except:
            return

    
    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):        
        wx, wy = self.camera.screen_to_world(x, y)
        self.schedule(lambda:self.show_select_tile(self.world.point_to_rect(wx,wy)))
        zoom = self.camera.zoom
        dx /= zoom
        dy /= zoom
        try:
            self.rect.on_mouse_drag(x,y,dx,dy,buttons,modifiers)
        except Exception:
            pass
        
    def on_mouse_release(self, x, y, button, modifiers):
        try:
            self.rect.on_mouse_release(x, y, button, modifiers)
        except:
            pass
        
        x, y = self.camera.screen_to_world(x,y) 
        try:
            from tcg.action import Hit, Drain, Shift
            from tcg.assembler import CellPosition
            ctx = self.tcg.context
            if self.block_hit_move and not self.me:
                return
            action = None
            match self.move_type:
                case 2:
                    if self.selected_cells:
                        cell = self.selected_cells.pop()
                        self.selected_cells.clear()
                        action = Shift(
                                    self.get_my_player(),
                                    cell, CellPosition(
                                        int(y // 64), int(x // 64)
                                    )
                                )
            if action:                          
                ctx.game.action(
                    action
                )
        except Exception as er: 
            core_log.error(er)
            raise er    
        
        try:
            self.rect.on_mouse_press(x,y,button,modifiers)
        except:
            return
