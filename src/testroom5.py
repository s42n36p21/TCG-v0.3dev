from core.Camera import ControllableCamera, CameraConfigs, SubCamera
from pyglet.shapes import Rectangle, Box, Circle
from core.scene import Scene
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
from core.scene import Scene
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
    
    # print(root.layout)
    # print()
    # print(style.styles_property)
    
    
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

LVL_NAME = 'lvl'
PLAYER_QUANTITY = 2
from pathlib import Path
lvl_path = Path(__file__).resolve().parent.parent.absolute()
with open(f'{str(lvl_path)}/levels/{LVL_NAME}.json', 'r', encoding='utf-8') as file:
    SCHEME = json.load(file)

PLAYERS = get_players(8)    
from pyglet.window.key import MOD_SHIFT, A, S, SPACE
from pyglet.window import key

scale_light = 10**6
OPEN_CHAT = HotKey(key.T)
OPEN_CHAT_WITH_SLASH = HotKey(key.SLASH)
RESTART = HotKey(key.R)
from core.graphics import ResourcePool, Visual, Material, Light, Geometry, Rect, Polygon, Circle as _Circle, Triangle, Line, ModifierVertex, Pool
class Game(_App):
    def setup(self):
        
        self.dbg_tex = texture= resource.texture('graphics/dbg1test.png')
        self.progress = 0
        self.poligon()
        self.sphere = Sphere(0,0,100,int(100*1.25),[200,190,55,255])
        
        self.debug = -1
        
        SCALE = 50
        
        self.batch_menu = Batch()
        
        self.prev_position = None
        self.menu = render_main_menu(*self.size, self.batch_menu)
        from gui.ui_event import WIDGET_COMMIT, WidgetEvent
        self.menu.bus.on(WIDGET_COMMIT)(self.on_commit)
        self.menu.master = self
        
        self.set_minimum_size(12*SCALE, 5*SCALE)
        self.rect = ResizeableBox(0,0,self.width,self.height,)
        self.rect.push_handlers(self)
        self.chat = Chat(self)
        self.camera = ControllableCamera(self,move_key=MIDDLE|RIGHT)
        self.bg_batch = Batch()
        self.chat.push_handlers(self)

        self.tcgame = game = GameBoard(self)
        
        
        self.hk = hk = HotKeyManager()
        self.elect: set = set() # OLD
            
        hk.add(OPEN_CHAT, self.get_task(self.schedule, self.chat.open))
        hk.add(OPEN_CHAT_WITH_SLASH, self.get_task(self.schedule, lambda:self.chat.open('/')))
        hk.add(HotKey(A, MOD_SHIFT), self.test_trigger)
        hk.add(HotKey(S, MOD_SHIFT), lambda:self.test_trigger(1))
        hk.add(HotKey(SPACE), self.rerender)

        self.mask = Batch()
        self.batch = Batch()
        self.fg_batch = Batch()
        r = StencilMaskReader()
        w = StencilMaskWriter()
        self.animator = Animator()
        self.color = [
            [255,0,0],
            [0, 0, 255]
        ]
       
        self.groups = [w, r]
        
        self.circl = Circle(0,0,50, group=w, batch=self.mask)
        self.rect1 = Rectangle(100,200, 100, 100, (240,10,10), group=r, batch=self.mask)

        self.source_lights = []
        
        assets_path = str(Path(__file__).resolve().parent.parent / 'assets')
        
        self.actor = PlayerActor((0,0),'Kell',speed=250, img=assets_path+'/graphics/actor.png')
        
        
        self.storage = Storage()
        self.scene = s = Scene(self)

        for h in reversed([self.chat, self.camera, self.scene, hk, self.actor, self.menu.mouse, self.menu.key]):
            self.push_handlers(h)
        
        
        self.board = Box(*get_box(self), thickness=2, color=(255,0,0)) # OLD

        self.pool = pool = ResourcePool()
        self.array = array = pool.new_array(1024,1024)
        
       
        
        
        # alb = resource.texture('graphics/metal_1_alb.png')
        # norm = resource.texture('graphics/metal_1_norm.png')
        # h = resource.texture('graphics/metal_1_h.png')
        # roug = resource.texture('graphics/metal_1_roug.png')
        # met = resource.texture('graphics/metal_1_met.png')
        mat = 'metal'
        self.load_materials()
        # metal = Material(
        #     albedo=resource.texture(f'graphics/{mat}_alb.png'),
        #     normal=resource.texture(f'graphics/{mat}_norm.png'),
        #     height=resource.texture(f'graphics/{mat}_h.png'),
        #     roughness=resource.texture(f'graphics/{mat}_roug.png'),
        #     metalness=resource.texture(f'graphics/{mat}_met.png'),
        #     pool=pool,
        #     array=array
        # )
        # mat='metal_1'
        # self.cell_mat = metal2 = Material(
        #     albedo=resource.texture(f'graphics/{mat}_alb.png'),
        #     normal=resource.texture(f'graphics/{mat}_norm.png'),
        #     height=resource.texture(f'graphics/{mat}_h.png'),
        #     roughness=resource.texture(f'graphics/{mat}_roug.png'),
        #     metalness=resource.texture(f'graphics/{mat}_met.png'),
        #     pool=pool,
        #     array=array
        # )
        # mat='wood'
        # self.wood_mat = Material(
        #     albedo=resource.texture(f'graphics/{mat}_alb.png'),
        #     normal=resource.texture(f'graphics/{mat}_norm.png'),
        #     height=resource.texture(f'graphics/{mat}_h.png'),
        #     roughness=resource.texture(f'graphics/{mat}_roug.png'),
        #     occlusion=resource.texture(f'graphics/{mat}_ao.png'),
        #     pool=pool,
        #     array=array
        # )
        
        # mat = 'brick'
        # brick = Material(
        #     albedo=resource.texture(f'graphics/{mat}_alb.png'),
        #     normal=resource.texture(f'graphics/{mat}_norm.png'),
        #     height=resource.texture(f'graphics/{mat}_h.png'),
        #     roughness=resource.texture(f'graphics/{mat}_roug.png'),
        #     occlusion=resource.texture(f'graphics/{mat}_ao.png'),
        #     pool=pool,
        #     array=array
        # )
        self.cell_mat = self.material['metal_1']
        w,h = self.size
        self.test_batch = Batch()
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

        self.cell_batch = Batch()
        self.visual_pool: list[Visual] = []
        # self.create_cell(material=metal2, batch=self.cell_batch, tile=1, pos=(0,0), color=(255,255,255,255), value='0')
        
        sq = Geometry(scale=self.size, shape=Rect(), translate=(00, 00,0), rotation=0, anchor=(0,0))
        self.test_s = Batch()
        self.test_s1 = self.bgg = Visual(
            self.material['wood'], sq,batch=self.test_s
        )
        self.light_batch = Batch()
        self.test_s1._program['sunColor'] = [0.9]*3
        self.test_s1._program['sunDirection'] = [0.5,0.5,1]
        self.test_s1._program['ambientStrength'] = .2
        
        
        self.light = Light([100,100,100],[100, 100, 100], [0.2/scale_light,0.5/scale_light,1], program=self.test_s1._program)
        self.light.attenuation = [0.2/scale_light*1000,0.5/scale_light*100,1]

        self.pool_o = Pool() 
        # self.pool_o = None

        self.setup_scene() # OLD
        self.dbg = dbg = MainBackground(texture, self.bg_batch)
        self.test = Sprite(texture) # OLD
        #dbg = MainBackground(self.tiles[8*6+6].get_texture(), self.bg_batch)
        
        # bg = self.storage.get_var('__default_background')
        # bg.set(dbg)
        # self.bg = bg

        self.gui_batch = Batch()
        
        

        self.world = TileWorld(64, 8)
       
        self.grid_lines = TileGrid(64.0,8,  self.bg_batch)
        self.selected_tile = Rectangle(0,0,0,0,color=[255,255,255,127],batch=self.fg_batch)
        self.fps = FPSDisplay(self, color=(128,255,128))
        
        

        self.cells_batch = Batch()
        asset_manager.batch = self.cells_batch
        lvl = Loader().load(SCHEME)
        builder = BuilderRCTL()
        self.tcg = TCGGame()
        ctx = _Ctx()
        self.tcg.context = ctx
        ctx.board = Board()
        ctx.game = self.tcg
        ctx.players = PlayersManager(ctx)
        ctx.rule = Rules()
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

        ctx.players.start()
        
        
        # game.build(SCHEME)
        # game.join(*PLAYERS)
        # game.restart(Modes.RECHARGED)
        
        
        self.camera.zoom_to(2)
        
        
        
        
        
        self.player = p = Rectangle(100,100,100,100,(255,0,0))
        p.anchor_position = [50, 50]
        
        x, y, = self.camera.position
        x = x + self.width / 2
        y = y + self.height / 2
        self.on_mouse_motion(x,y,0,0)
        
        self.actor_light = SourceLight(0, 0, (50,50,50,255), Light([-100,-100,20], [200, 50, 50], [0.2/scale_light,0.5/scale_light,1], program=self.test_s1._program), self.light_batch)
        self.source_lights.append(
            self.actor_light
        )
        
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

    def load_materials(self):
        self.material = dict()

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
        
    def on_commit(self, event):        
        print("Получены данные от виджета на сцене")
        print("WIDGET_TYPE =", type(event.widget))
        print("VALUE =", event.value)
        r, g, b = asset_manager.config.golden_color
        match event.widget._id:
            case 'r':
                r = int(event.value * 255)
            case 'g':
                g = int(event.value * 255)
            case 'b':
                b = int(event.value * 255)
        asset_manager.config.golden_color = (r, g, b)
        for c in self.tcg.context.board.buffer:
            c.view.set_gold()
        print((r, g, b))

    def create_cell(self, material, batch, tile=1, pos=(0,0), color=(255,255,255,255), value='null'):
        tile = (1/tile,)*2
        # print('Создали клекту')s
        
        def rect_data(size, gap, nl=1):
            return [
            # x, y, w, h, n
            [0, 0, 0, gap, gap, (-1, -1, nl)],
            [0, gap, 0, size-2*gap, gap, (0, -1, nl)],
            [0, 0, gap, gap, size-2*gap, (-1, 0, nl)],
            [10, gap, gap, size-2*gap, size-2*gap, (0, 0, nl)],
            [0, size-gap, 0, gap, gap, (1, -1, nl)],
            [0, size-gap, gap, gap, size-2*gap, (1, 0, nl)],
            [0, size-gap, size-gap, gap, gap, (1, 1, nl)],
            [0, 0, size-gap, gap, gap, (-1, 1, nl)],
            [0, gap, size-gap, size-2*gap, gap, (0, 1, nl)],
        ]
        
        size = 64 - 16
        gap = 2 
        
        H, L = 200, 50
        
        data = rect_data(size, gap)
        move = 8 + 64 * pos[0], 8 + 64 * pos[1]
        for z, x, y, w, h, n in data:
            self.visual_pool.append(
                Visual(material, batch=batch, pool=self.pool_o, 
                    geometry=Geometry(scale=(w, h), translate=(move[0]+x, move[1]+y, z)),
                    modifier=ModifierVertex(normal=n, tileing=tile#, color=(107, 74, 61)
))                  
            )
        
        r = 6
        data = [
            [12, 4, 4],
            [12, 4, size-4-r],
            [12, size-4-r, 4],
            [12, size-4-r, size-4-r],
        ]
        s = 12
        hn = 4
        for z, x, y in data:
            self.visual_pool.append(
                Visual(material, batch=batch,  pool=self.pool_o,
                    geometry=Geometry(shape=_Circle(2, s+1), scale=(r, r), translate=(move[0]+x, move[1]+y, z)),
                    modifier=ModifierVertex(color=(127, 127, 127), tileing=tile))
            )
            tau = pi * 2 / s
            v = [[cos(i * tau),  sin(i * tau), hn] for i in range(s)]
            self.visual_pool[-1]._vertex_list.aNormal[:] = [0, 0, hn] + sum(v, start=[])    
        ms = size
        size = 12
        gap = 1
        data = rect_data(size, gap)
        
        for dx, dy, rot in [[3,3+3+size, 270],[3+3+size,3, 180],[ms-3-size,ms-3-3-size-size, 90],[ms-3-3-size-size,ms-3-size, 0]]:
            
            for z, x, y, w, h, n in data:
                self.visual_pool.append(
                    Visual(material, batch=batch,  pool=self.pool_o,
                        geometry=Geometry(scale=(w, h), translate=(move[0]+x+dx, move[1]+y+dy, z+10)),
                        modifier=ModifierVertex(normal=n, tileing=tile))
                )
            dark = 80
            r, g, b = 2.0, .1, .1
            self.visual_pool.append(
                Visual(material, batch=batch,  pool=self.pool_o,
                    geometry=Geometry(shape=Polygon(
                        [3.5,0],[3.5,5],[0,5],[5,10],[10,5],[6.5,5],[6.5,0]
                        ), scale=(8, 8), translate=(move[0]+dx+2, move[1]+dy+2, 5), anchor=[.5,.5],rotation=rot-45),
                    modifier=ModifierVertex(normal=(0,0,1), color=(int(dark),int(dark),int(dark)), tileing=tile))
                    # modifier=ModifierVertex(normal=(0,0,1), color=(255+5,255+5,255+5), tileing=tile))
                    )
        size = 16
        gap = 1
        data = rect_data(size, gap, 2)
        dx, dy = 16,16
        for z, x, y, w, h, n in data:
            self.visual_pool.append(
                Visual(material, batch=batch,  pool=self.pool_o,
                    geometry=Geometry(scale=(w, h), translate=(move[0]+x+dx, move[1]+y+dy, z+10)),
                    modifier=ModifierVertex(normal=n, tileing=tile))
                )
        self.visual_pool.append(
                Visual(material, batch=batch,  pool=self.pool_o,
                    geometry=Geometry(scale=(12, 12), translate=(move[0]+16+2, move[1]+16+2, z+10)),
                    modifier=ModifierVertex(normal=n, color=[10,10,10], tileing=tile))
                )  
        
        

        lime = 150, 255, 150
        lime = 255, 150, 150
        lime = color
        fs = 12
        scale = 4
        dt = str(value)
        # dt = 'TEST'
        from pyglet.gl import GL_LINEAR
        texture = Label(dt, font_size=fs * scale, color=lime, anchor_x='center', anchor_y='center',weight='bold', dpi=72).get_as_texture(GL_LINEAR, GL_LINEAR)
        w, h = texture.width, texture.height
        # self.chat.write(str([w, h]))
        from pyglet.font.base import Font
        font: Font = Label(dt, font_size=fs * scale, color=lime, anchor_x='center', anchor_y='center',weight='bold', dpi=72).document.get_font()
        small_correct = font.descent
        # self.chat.write(f'small_correct = {small_correct}')
        
        size = max(w, h + small_correct * 2)
        tw = size / fs
        th = size / fs
        
        padx = (size - w) / 2 / tw
        pady = (size - h) / 2 / tw + .5

        
        # self.chat.write(str([tw, th]))

        # bg = Rectangle(move+16+ padx + 2 , move+16 + pady+ 2, w / tw, h / tw, batch=batch, )
        # self.visual_pool.append(bg)
        
        dg = [[-1,-1,40],[0,-1,100],[1,-1,40],
                          [-1,0,100],[0,0,255],[1,0,100],
                          [-1,1,40],[0,1,100],[1,1,40],
                          ]
        
        dg = [[0,0,255]]

        for dx, dy, t in dg:
            text = Sprite(texture, move[0]+16+ padx + 2 +dx*.5 , move[1]+16 + pady+ 2+dy*0.5, 0, batch=batch)
            # text = Label(dt, move+16+ padx + 2 , move+16 + pady+ 2, font_size=fs * scale, color=lime, anchor_x='center', anchor_y='center',weight='bold', font_name='Verdana', dpi=96, batch=batch) 
            self.visual_pool.append(text)
            text.scale_x = 1 / tw 
            text.scale_y = 1 / ((size) / fs)
            text.opacity = t

    def on_tcg_cell_hovered(self, cell: Cell):
        return
        if self.hovered[0] is not None:      
            if self.hovered[0] == cell:
                return
        
        if self.hovered[1] is not None:
            self.hovered[1].undo()
            self.hovered[1] = None
            
        self.hovered[0] = cell
        if cell is None:
            return
        
        def fn(a):
            
            view = cell.view.result
            row, col = cell.model.position
            
            view.scale = a / 2
            pos = Vec3(col*TILE_SIZE, row*TILE_SIZE, 0)
            pos = pos-([(a - 1) * 32 ]*2 + [0])
            view.position = list(pos)
            
        self.hovered[1] = Animation(
                1., 1.3,.1,fn,exit_value=[0]
            )
        
        self.animator.animate(
            self.hovered[1]
        )
        
        
    def setup_scene(self):
        self.units = u = []
        self.tileset = pyglet.resource.image('graphics/test_tilemap.png')
        texture = self.tileset
        gl.glBindTexture(texture.target, texture.id)
        gl.glTexParameteri(texture.target, gl.GL_TEXTURE_MIN_FILTER, gl.GL_NEAREST)
        gl.glTexParameteri(texture.target, gl.GL_TEXTURE_MAG_FILTER, gl.GL_NEAREST)
        self.tiles = []
        tile_height = 32
        tile_width = 32
        rows = self.tileset.height // tile_height
        cols = self.tileset.width // tile_width
        
        def create_object(x, y, u,v,span_x=1,span_y=1):
            for dy in range(span_y):
                for dx in range(span_x):
                    self.units.append(
                        Sprite(
                            self.tiles[8 * (v+dy) + (u+dx)], 
                            (x+dx) * tile_width,(dy+y)*tile_height,0
                        )
                    )
        
        for y in range(rows):
            for x in range(cols):
                tile = self.tileset.get_region(
                    x * tile_width, 
                    y * tile_height, 
                    tile_width, 
                    tile_height
                )
                self.tiles.append(tile)
        
        
        for y in range(rows):
            for x in range(cols):
                #u.append(Sprite(self.tiles[y * 8 + x], x * tile_width,y*tile_height,0))
                u.append(Sprite(
                    self.tiles[8 * 5 + 1],
                    x * tile_width,y*tile_height,0
                ))
        u.append(
            Sprite(
                self.tiles[8*6+6],x * tile_width,y*tile_height,0
            )
        )
        create_object(4,4, 5,0,3,2)
        create_object(2,5, 5,4,2)
        create_object(3,5, 6,5)
        create_object(0,6, 6,3,2)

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
        #self.chat.on_mouse_scroll(x,y,scroll_x,scroll_y)
        pass


    def ams_handler(self, *args):
        from tcg.editor import Editor
        from tcg.assembler import CellPosition
        from tcg.game import GameStateEdit
        opr, *opds = args
        opr:str = opr.upper()
        if not isinstance(self.tcg.state, GameStateEdit):
            return
        
        match opr:
            case 'CRT':
                row, col, *tc = opds
                cell_type = int(tc[0]) if tc else 0
                self.tcg.state.editor.tool.safecreate(int(row), int(col), cell_type)
            case 'DEL':
                row, col = opds
                self.tcg.state.editor.tool.safedelete(CellPosition(int(row), int(col)))
            case 'LNK':
                row, col, row2, col2, = opds
                self.tcg.state.editor.tool.link(CellPosition(int(row), int(col)), CellPosition(int(row2), int(col2)))
            case 'ULNK':
                row, col, row2, col2, = opds
                self.tcg.state.editor.tool.unlink(CellPosition(int(row), int(col)), CellPosition(int(row2), int(col2)))
            case 'MDF':
                pass
            case 'RPL':
                row, col, row2, col2, row3, col3, = opds
                from game import grid_shape
                past = []
                for x, y, t in grid_shape.rect(row, col, row2, col2):
                    if self.tcg.state.editor.board.map.select(y-row, x-col) is not None:
                        past.append((x-col, y-row))
                for x, y, in past:
                    self.tcg.state.editor.tool.safecreate(y+row3, x+col2, 0)
            case 'DRW':
                from game import grid_shape
                k = len(opds)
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
            self.redraw_board()
        
        if cmd.startswith('test light'):
            num = cmd[len('test light'):]
            num = int(num) if num else 1
            for i in range(num):
                self.walk_light()

    def redraw_board(self):
        # print('Произошёл перерес')
        for i in self.visual_pool:
            i.delete()
        self.visual_pool.clear()
        
        for cell in self.tcgame.cells.values():
            cell: Cell
            
            cell.view.new_view(self.create_cell, self.cell_mat)
            
    def electric(self, cell: Cell):
        color = cell.model.owner.get_color()
        row, col = cell.model.position
        x, y = col * 64, row * 64

        view = Area(x+8, y+8, 64-16, 64-16, color, group=asset_manager.PARTICLE_GROUP, batch=asset_manager.batch)
        self.elect.add(view)
        
        def setter(a):
            nonlocal view
            if view not in self.elect:
                return
            fin, t = a
            if fin:
                print('Удалили')
                view.vertex_list.delete()
                self.elect.discard(view)
                return
            view.shader_program['iTime'] = t
            view.shader_program['iTime'] += 5 if random() < 0.1 else 0
        anim = Animation([0,0.],[1,1],0.25, setter)
        self.animator.animate(
            anim
        )
    
    def on_draw(self):
        super().on_draw()
        
        with self.camera:
            
            # self.bg_batch.draw()
            self.test_s.draw()
            #self.test.draw()
            # for i in self.units:
                # i: Sprite
                # i.draw()
            self.tcgame.draw()
            
            
            #self.mask.draw()
            #self.batch.draw()
            # self.fg_batch.draw()
            # for anim in self.elect:
            #     anim.draw()
                #self.sphere.draw()
            # with SubCamera(self,) as cam:
                # print(cam.current_projection)
                # 
            # with SubCamera(self,position=(100, 100)) as cam:
                # print(cam.current_projection)
            self.cell_batch.draw()
            self.cells_batch.draw()
            self.light_batch.draw()
            # self.test_batch.draw()
            # self.rect.draw()
            self.actor.draw()
            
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

        #self.batch_menu.draw()
       # self.gui_batch.draw()
        self.batch_menu.draw()
        self.chat.draw()
        # RoundedRectangle(100, 100, 100, 15, 7.5).draw()
        # self.fps.draw()
    
    def poligon(self):
        from pyglet.sprite import Sprite, SpriteGroup, vertex_source
        from pyglet.graphics import Batch, shader
        fragment_source = """#version 150 core
    in vec4 vertex_colors;
    in vec3 texture_coords;
    out vec4 final_colors;

    uniform sampler2D sprite_texture;

    void main()
    {
        final_colors = texture(sprite_texture, texture_coords.xy) * vertex_colors;
        
        // No GL_ALPHA_TEST in core, use shader to discard.
        if(final_colors.a < 0.1){
            discard;
        }
    }
"""
        
        vertex_shader = shader.Shader(vertex_source, "vertex")
        fragment_shader = shader.Shader(fragment_source, "fragment")
        depth_shader = shader.ShaderProgram(vertex_shader, fragment_shader)
        
        self.p_obj = [
            Rectangle(200, 200, 200, 200, color=[0,255,0,127]),
            Sprite(Label('Ишачий хуй', font_size=50).get_as_texture(),x=190,y=190,program=depth_shader),      
            Rectangle(100, 100, 200, 200, color=[255,0,0,127]),
        ]
        self.p_batch = Batch()

        for i in self.p_obj:
            i.batch = self.p_batch
    
    def rerender(self):
        self.debug = (self.debug + 1) % 7
            

    def on_resize(self, width, height):
        self.camera.on_resize(width, height)
        # self.storage.get('__default_background').on_resize(width, height)
        # self.chat.on_resize()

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
        self.tcgame.update(dt)
        self.menu.update(dt)
        self.tcg.update(dt)
        self.light.color = self.tcg.context.players.current().energy.get_color()
        try:
            self.light.update()
            from tcg.action import Hover
            self.tcg.action(Hover(
                self.tcg.context.players.current(),
                *self.world_position
            ))
        except Exception as er:
            self.chat.send(str(er))
        
        self.animator.update(dt)
        self.sphere.vertex_list.delete()
        self.sphere = Sphere(*self.world_position,10,int(10*1.25),self.tcg.context.players.current().energy.get_color(), asset_manager.batch, asset_manager.PARTICLE_GROUP2)
        self.sphere.update(dt +  random() * 1000)
        
        x, y = self.camera.position
#        SpriteWithLighting.get_default_program()['viewPos'] = [*self.camera.position, -50]
        # for cell in self.tcgame.cells.values():
        #     cell: Cell
        #     cell.view.update()
        
        
        # self.light.color = self.tcgame.players.current().get_color()
        # self.light.color = (250, 250, 250)
        cx, cy = self.camera.position
        # cx += self.width/2
        # cy += self.height/2
        self.test_s1._program['viewPosition'] = cx, cy, 100
        self.progress += dt / 2
        self.progress %= 1
        self.update_background()
        # for v in self.visual_pool:
        #     if isinstance(v, Visual) and isinstance(v._geometry._shape, Polygon):
        #         v._vertex_list.rotation = (360 * self.progress,) * v._geometry.count_vertexs
        self.actor.update(dt)
        self.actor.update_effect(dt)
        self.actor_light.x, self.actor_light.y = self.actor.position
        self.light.update()
        self.actor_light.update()
        self.actor_light.r[0].visible= False
        
        for l in self.source_lights:
            l.light.update()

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
        w, h = self.size
        nx, ny = x/w*2-1, y/h*2-1 
        
        
        wx, wy = self.camera.screen_to_world(x, y)
        self.circl.position = wx, wy
        self.world_position = (wx, wy)
        
        
        self.schedule(lambda:self.show_select_tile(self.world.point_to_rect(wx,wy)))
        x, y = self.camera.screen_to_world(x,y) 
        self.tcgame.on_mouse_motion(x,y,0,0)
        cx, cy = self.camera.position
        self.light.position = (x,y,100)
        # self.light.update()
        

       
        
        # SpriteWithLighting.get_default_program()['viewPos'] = [cx, cy, 100]
        # SpriteWithLighting.get_default_program()['lightPos'] = [x,y,100]
        
        # self.storage.get('__default_background').shader_program['viewPos'] = [cx, cy, 100]
        # self.storage.get('__default_background').shader_program['lightPos'] = [x,y,100]
        
    def on_mouse_press(self, x, y, button, modifiers):
        x, y = self.camera.screen_to_world(x,y) 
        try:
            from tcg.action import Hit
            from tcg.assembler import CellPosition
            ctx = self.tcg.context        
            ctx.game.action(
                Hit(
                    ctx.players.current(),
                    CellPosition(
                        int(y // 64), int(x // 64)
                    )
                )
            )
        except Exception as er:
            core_log.error(er)
            raise er    
        
        
        self.tcgame.on_mouse_press(x,y,button,modifiers)
        self.rect.on_mouse_press(x,y,button,modifiers)
        return


    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):        
        wx, wy = self.camera.screen_to_world(x, y)
        self.schedule(lambda:self.show_select_tile(self.world.point_to_rect(wx,wy)))
        zoom = self.camera.zoom
        dx /= zoom
        dy /= zoom
        self.rect.on_mouse_drag(x,y,dx,dy,buttons,modifiers)
        
        
    def on_mouse_release(self, x, y, button, modifiers):
        self.rect.on_mouse_release(x, y, button, modifiers)
    


# class Game(App):
#     def setup(self):
#         self.fps = FPSDisplay(self, color=(128,255,128))
#         return super().setup()
#     def on_draw(self):
#         self.clear()
#         self.fps.draw()