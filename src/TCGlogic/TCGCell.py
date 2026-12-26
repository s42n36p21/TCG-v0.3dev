from enum import Enum, auto
from typing import List, Tuple
from .Settings import Settings
from pyglet.graphics import Batch, Group
from pyglet.sprite import Sprite
from pyglet.image import load
from pyglet.shapes import Rectangle, Sector, Box
from pyglet import gl
from pyglet.text import Label
from colorsys import hsv_to_rgb
from collections import deque
import pyglet
from .Settings import ASSET_DIR
#from TCGBoard import GameBoard


class RULES: # ЗАДЕЛ НА БУДУЩЕЕ
    _context = None
    
    BLOCK_SURROUNDED = 0
    BLOCK_INSULAR = 0
    HIDE_MODE = 0
    FOG_OF_WAR = 0
    ONLINE_MODE = 0
    WALLS = 1
    
    @classmethod
    def context(cls, ctx=None):
        cls._context = ctx
    
    @classmethod
    def is_hide(cls, cell):
        a_factor = b_factor = c_factor = False
        try:
            owner = RULES._context.this if cls.ONLINE_MODE else RULES._context.players.ptr.value
        except:
            owner = Energy.NEUTRAL
        a_factor = cls.HIDE_MODE and (cell.owner not in [owner, Energy.NEUTRAL]) 
        b_factor = cls.FOG_OF_WAR and cls.BLOCK_INSULAR and (not RULES.reachable(cell, owner))

        return a_factor or b_factor

    @classmethod
    def reachable(cls, cell, owner):
        if not cls.BLOCK_INSULAR:
            return True
        try:
            if cls._context.players.ptr.immunity:
                return True
        except:
            return True
        if cell.owner == owner:
            return True
        
        visited = set()
        queue = deque([cell])
        visited.add(cell)
        
        while queue:
            current = queue.popleft()
            for next in current.incoming_links:
                if (next not in visited):
                    if next.owner == owner:
                        return True
                    if next.owner == Energy.NEUTRAL:
                        visited.add(next)
                        queue.append(next)
    @classmethod
    def surrounded(cls, cell):
        if not cls.BLOCK_SURROUNDED or cell.owner != Energy.NEUTRAL:
            return 
        
        sur = {en.owner for en in cell.outgoing_links}
        
        if (len(sur) == 1):
            return sur.pop()
        
settings = Settings()
settings.load()

def load_pixel_texture(filename):
    """Загружает текстуру с пиксельной фильтрацией"""
    image = load(filename)
    texture = image.get_texture()
    
    gl.glBindTexture(texture.target, texture.id)
    gl.glTexParameteri(texture.target, gl.GL_TEXTURE_MIN_FILTER, gl.GL_NEAREST)
    gl.glTexParameteri(texture.target, gl.GL_TEXTURE_MAG_FILTER, gl.GL_NEAREST)
    
    return texture


img_body = load_pixel_texture(ASSET_DIR / 'simple_cell.png')
img_body_nm = load_pixel_texture(ASSET_DIR / 'normal_mac_cell.png')
img_magic_body = load_pixel_texture(ASSET_DIR / 'magic_cell.png')
img_close_body = load_pixel_texture(ASSET_DIR / 'close_cell.png')

img_n = load_pixel_texture(ASSET_DIR / 'N.png')
img_e = load_pixel_texture(ASSET_DIR / 'E.png')
img_s = load_pixel_texture(ASSET_DIR / 'S.png')
img_w = load_pixel_texture(ASSET_DIR / 'W.png')
img_side = [img_n,img_e,img_s,img_w]

img_2n = load_pixel_texture(ASSET_DIR / '2N.png')
img_2e = load_pixel_texture(ASSET_DIR / '2E.png')
img_2s = load_pixel_texture(ASSET_DIR / '2S.png')
img_2w = load_pixel_texture(ASSET_DIR / '2W.png')
img_2side = [img_2n,img_2e,img_2s,img_2w]

img_n2n = load_pixel_texture(ASSET_DIR / 'N2N.png')
img_e2e = load_pixel_texture(ASSET_DIR / 'E2E.png')
img_s2s = load_pixel_texture(ASSET_DIR / 'S2S.png')
img_w2w = load_pixel_texture(ASSET_DIR / 'W2W.png')
img_D2side = [img_n2n,img_e2e,img_s2s,img_w2w]

TILE_SIZE = 64
PAD = 16
HALF_PAD = PAD / 2
RIVER_GAP = HALF_PAD + 4
CELL_SIZE = TILE_SIZE - PAD
CELL_GRID = CELL_SIZE / 3
DISPLAY_POS = HALF_PAD + CELL_GRID


N = 1 << 0
E = 1 << 1
S = 1 << 2
W = 1 << 3
ALL = N | E | S | W

_2N = 1 << 4
_2E = 1 << 5
_2S = 1 << 6
_2W = 1 << 7

N2N = N | _2N
E2E = E | _2E
S2S = S | _2S
W2W = W | _2W

SIDES = [N, E, S, W, # CLASSIC
         _2N, _2E, _2S, _2W, # DOUBLE
        N2N, E2E, S2S, W2W, # SPLIT
        ]

ARROW_ATTR = dict(
    #side = row col rot fmt
    N = [2, 1, 0, 0],
    E = [1, 2, 90, 0],
    S = [0, 1, 180, 0],
    W = [1, 0, -90, 0],
    _2N = [2, 1, 0, 1],
    _2E = [1, 2, 90, 1],
    _2S = [0, 1, 180, 1],
    _2W = [1, 0, -90, 1],
    N2N = [2, 1, 0, 2],
    E2E = [1, 2, 90, 2],
    S2S = [0, 1, 180, 2],
    W2W = [1, 0, -90, 2],
)

ARROW_ATTR = [
    [2, 1, 0, 0],
    [1, 2, 90, 0],
    [0, 1, 180, 0],
    [1, 0, -90, 0],
]


IMG = img_side + img_2side + img_D2side

from random import choice, random
class Energy(Enum):
    NEUTRAL = auto()
    OTHER = auto()

    P1 = auto()
    P2 = auto()
    P3 = auto()
    P4 = auto()
    P5 = auto()
    P6 = auto()
    P7 = auto()
    P8 = auto()
    
    
    def get_color(self):
        return get_color(self)
    
    @classmethod
    def random(self):
        change = random() < 0.0
        return self.NEUTRAL if change else choice([self.P1,self.P2,self.P3,self.P4,
                       self.P5,self.P6,self.P7,self.P8])
    
P_ENERGY = [
    Energy.P1,
    Energy.P2,
    Energy.P3,
    Energy.P4,
    Energy.P5,
    Energy.P6,
    Energy.P7,
    Energy.P8
]

S_ENERGY = [
    Energy.NEUTRAL,
    Energy.OTHER 
]


def get_color(energy):
    return {
        Energy.NEUTRAL: (250,250,250),
        Energy.OTHER: (132,132,132),
            
        
        Energy.P1: (255, 150, 150),    # Теплый розовый
        Energy.P2: (150, 255, 150),    # Светло-лаймовый
        Energy.P3: (150, 150, 255),    # Лавандово-синий
        Energy.P4: (255, 255, 150),    # Солнечный желтый
        Energy.P5: (255, 150, 255),    # Орхидея
        Energy.P6: (150, 255, 255),    # Аквамарин
        Energy.P7: (255, 200, 100),    # Апельсиновый
        Energy.P8: (100, 115, 255) 
        }[energy]


class CellModel:
    position: Tuple[int, int]
    owner: Energy
    input_owner: Energy
    power: int
    input_power: int
    outgoing_links: List['CellModel']
    incoming_links: List['CellModel']
    
    def __init__(self, position):
        self.position = tuple(position)
        self.owner = Energy.NEUTRAL
        self.power = 0
        self.input_owner = None
        self.input_power = 0
        self.outgoing_links = []   # ссылки на другие клетки
        self.incoming_links = []   # ссылки от других клеток
        
    def __eq__(self, other: 'CellModel'):
        return self.position == other.position

    def __hash__(self):
        return hash(self.position)
    
    def is_full(self):
        return self.owner != Energy.NEUTRAL and self.power >= self.lim_power()
    
    def is_considered(self):
        return self.owner != Energy.NEUTRAL
    
    def lim_power(self):
        return len(self.outgoing_links)
    
    def hit(self, position=None, owner=None):
        owner = owner or self.owner
        position = position or self.position
        
        if (pl := RULES.surrounded(self)):
            if (pl != Energy.NEUTRAL) and pl != owner:
                return
        
        if not RULES.reachable(self, owner):
            return

        return self.position == position and (self.owner in (owner, Energy.NEUTRAL))
    
    def link(self, other: 'CellModel'):
        self.outgoing_links.append(other)
        other.incoming_links.append(self)
        
    def charge(self, owner, amount=1):
        self.input_power += amount
        self.input_owner = owner if self.input_owner in [None, owner] else Energy.NEUTRAL
    
    def fill(self):
        self.power += self.input_power
        self.input_power = 0
        self.owner = (self.owner if self.input_owner is None else self.input_owner) if self.power else Energy.NEUTRAL
        self.input_owner = None
        
    def reaction(self):
        if self.is_full():
            self.power = 0
            for cell in self.outgoing_links:
                cell.charge(self.owner)
                #self.owner = Energy.NEUTRAL
            
    def copy(self):
        cell = CellModel(self.position)
        
        cell.owner = self.owner
        cell.power = self.power
        cell.input_power = self.input_power
        cell.incoming_links = self.incoming_links.copy()
        cell.outgoing_links = self.outgoing_links.copy()
        
    def delete(self):
        for cell in self.incoming_links:
            cell: CellModel
            cell.outgoing_links.remove(self)
            
        for cell in self.outgoing_links:
            cell: CellModel
            cell.incoming_links.remove(self)
        
        self.outgoing_links.clear()
        self.incoming_links.clear()
    
    def __repr__(self):
        row, col = self.position
        
        return f'<Cell row={row} col={col} power={self.power} owner={self.owner.name}>'
    
def get_side(cell:CellModel, other: CellModel, dist=1):
    r1, c1 = cell.position
    r2, c2 = other.position
    dx = (c2-c1)
    dy = (r2-r1)

    if dx == 0:
        if dy == dist:
            return N
        elif dy == -dist:
            return S
    elif dy == 0:
        if dx == dist:
            return E
        elif dx == -dist:
            return W
    
    return 0    
    
from pyglet.gl import *

blend_src: int = GL_SRC_ALPHA
blend_dest: int = GL_ONE_MINUS_SRC_ALPHA
GOAST = 0
OPACITY = 192

class CellView:
    SENSOR_GROUP = Group(order=0)
    BODY_GROUP = Group(order=1)
    PARTICLE_GROUP = Group(order=2)
    
    SENSOR_TYPE = 0
    HIDE_GROUP = Group(order=0.5)
    
    
    
    def __init__(self, cell_model: CellModel, batch=None):
        self.model = cell_model
        self.batch = batch or Batch()
        self.hide = 0

        self._setup()
        
        row, col = cell_model.position
        
        self.display = Rectangle(PAD*2,PAD*2, 2*(TILE_SIZE-PAD-PAD), 2*(TILE_SIZE-PAD-PAD),
                                 color=(0,0,0), batch=self.render_batch , group=self.SENSOR_GROUP, 
                                 blend_dest=blend_dest, blend_src=blend_src)

        self.body = Sprite(img_body, 0, 0, batch=self.render_batch, group=self.BODY_GROUP,
                          blend_dest=blend_dest, blend_src=blend_src)
        
        self.body.scale = 2
        self.sides = []
        self.sensor = None
        
        self.result = None
        
        
    
    def _setup(self):
        self.render_batch = Batch()
        self.texture = pyglet.image.Texture.create(TILE_SIZE*2, TILE_SIZE*2,)# min_filter=GL_NEAREST, mag_filter=GL_NEAREST)
        self.fbo = pyglet.image.Framebuffer()
        self.fbo.attach_texture(self.texture)
        self.result = None
    
    def render_sides(self):
        for side in self.sides:
            side.delete()
        self.sides.clear()
        
        f_side = 0
        
        for cell in self.model.outgoing_links:
            f_side |= get_side(self.model, cell)
        for cell in self.model.outgoing_links:
            f_side |= get_side(self.model, cell, 2) << 4
        
        row, col = self.model.position
        
        x, y = TILE_SIZE * col, TILE_SIZE * row
        xx, yy = x + TILE_SIZE , y + TILE_SIZE,

        blend_dest = GL_ONE_MINUS_SRC_ALPHA
        blend_src = GL_SRC_ALPHA

        self.sides = [Sprite(IMG[index], 0,0,
                              batch=self.render_batch, group=self.PARTICLE_GROUP,
                              blend_dest=blend_dest, blend_src=blend_src) \
            for index, side in enumerate(SIDES) if (side & f_side) == side]
        if RULES.WALLS:
            WALL_COLOR = (48,24,7)
            self.walls = []
            pad = PAD / 2
            if not (N2N & f_side):
                self.walls.append(Rectangle(x-pad, yy-pad, TILE_SIZE+2*pad, pad*2, batch=self.batch, color=WALL_COLOR))
            if not E2E & f_side:
                self.walls.append(Rectangle(xx-pad, y-pad, pad*2, TILE_SIZE+2*pad, batch=self.batch, color=WALL_COLOR))
            if not S2S & f_side:
                self.walls.append(Rectangle(x-pad, y-pad, TILE_SIZE+2*pad, pad*2, batch=self.batch, color=WALL_COLOR))
            if not W2W & f_side:
                self.walls.append(Rectangle(x-pad, y-pad, pad*2, TILE_SIZE+2*pad, batch=self.batch, color=WALL_COLOR))
            
        for s in self.sides:
            s.scale = 2
                
    def goast(self):
        if not GOAST:
            return
        
        for s in self.sides:
            s.opacity = OPACITY
        self.body.opacity = OPACITY
        if self.sensor:
            self.sensor.opacity = OPACITY
        self.display.opacity = OPACITY        
           
    def render_sensor(self):

        if self.sensor is not None:
            self.sensor.delete()
        
        row, col = self.model.position
        cx, cy = col*TILE_SIZE + TILE_SIZE/2, row*TILE_SIZE + TILE_SIZE/2
        
        blend_dest = GL_ONE_MINUS_SRC_ALPHA
        blend_src = GL_SRC_ALPHA
        
        if settings.sensor_type:
            lim_power = self.model.lim_power() or float('inf')
            progress = self.model.power / lim_power
            self.sensor = Sector(32*2,32*2, TILE_SIZE/3*2, None,-360*progress, start_angle=90,
                                color=(*get_color(self.model.owner)[:3], 255), 
                                group=self.SENSOR_GROUP, batch=self.render_batch,
                                blend_dest=blend_dest, blend_src=blend_src)
            
        else:
            self.sensor = Label(str(self.model.power), 32*2,32*2+2, anchor_x='center', anchor_y='center', 
                               color=(*get_color(self.model.owner)[:3], 255), font_size=11*2, weight='bold',dpi=96,
                               group=self.SENSOR_GROUP, batch=self.render_batch)
            self._hider_frame = Box(32,32, 32, 32,self.hide,color=(0,0,0),batch=self.batch,group=self.HIDE_GROUP)
    
    def update(self):
        if self.sensor is None:
            return
        self.goast()
        if RULES.is_hide(self.model):
            if settings.sensor_type:
                self.sensor.angle = -360
            else:
                self.sensor.text = '?'
            self.sensor.color = (*get_color(Energy.OTHER)[:3], 255)
        else:
            if settings.sensor_type:
                lim_power = self.model.lim_power() or float('inf')
                progress = self.model.power / lim_power
                self.sensor.angle = -360*progress
            else:
                self.sensor.text = str(self.model.power)
            self.sensor.color = (*get_color(self.model.owner)[:3], 255)
            self._hider_frame = Box(32+16,32+16,64-32,64-32,self.hide,color=(0,)*3,batch=self.render_batch,group=self.HIDE_GROUP)
    
            
        # Устанавливаем opacity для всех элементов

        self.render()

    def render(self):
        self.fbo.bind()
        glClearColor(0,0,0,0)
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        self.render_batch.draw()
        self.fbo.unbind()
        row, col = self.model.position
        
        if self.result:
            self.result.delete()
        self.result = Sprite(self.texture,col*TILE_SIZE, row*TILE_SIZE, batch=self.batch, )
        self.result.scale = 1/2
        self.result.opacity = 255
        
    def destroy(self):
        self.body.delete()
        self.display.delete()
        if self.sensor is not None:
            self.sensor.delete()
        for side in self.sides:
            side.delete()

    def draw(self):
        self.batch.draw()    

from pyglet.image.atlas import TextureBin, TextureAtlas
from pyglet import resource
from pyglet.gl import GL_NEAREST
from pyglet.sprite import SpriteGroup, Sprite

class CellAssetManager:
    def __init__(self):
        self.fbo = pyglet.image.Framebuffer()
        self.assets = {}
        self.atlas = TextureAtlas()
        self.extended_atlas = TextureBin()
        
    def load_single_image(self, path: str):
        path = str(path)
    
    def set_filter_nearest(self):
        self.atlas.texture.min_filter = GL_NEAREST
        self.atlas.texture.mag_filter = GL_NEAREST
        for atlas in self.extended_atlas:
            atlas.texture.min_filter = GL_NEAREST
            atlas.texture.mag_filter = GL_NEAREST
        
    def load_cell_casing(self):
        pass
    
    def load_cell_arrow(self):
        pass
    
    def load_cell_modifier(self):
        pass
    
    def render_cell_display(self):
        pass


class SpriteWithLightingGroup(Group):
    def __init__(self, texture, normal_texture, blend_src: int, blend_dest: int,
                 program, parent: Group | None = None) -> None:
        super().__init__(parent=parent)
        self.texture = texture
        self.normal_texture = normal_texture
        self.blend_src = blend_src
        self.blend_dest = blend_dest
        self.program = program

    def set_state(self) -> None:
        self.program.use()

        glActiveTexture(GL_TEXTURE0)
        glBindTexture(self.texture.target, self.texture.id)

        glActiveTexture(GL_TEXTURE1)
        glBindTexture(self.normal_texture.target, self.normal_texture.id)
        
        self.program['normal_map'] = 1
        
        glEnable(GL_BLEND)
        glBlendFunc(self.blend_src, self.blend_dest)

    def unset_state(self) -> None:
        glDisable(GL_BLEND)
        self.program.stop()
    
        def __eq__(self, other: SpriteGroup) -> bool:
            return (other.__class__ is self.__class__ and
                self.program is other.program and
                self.parent == other.parent and
                self.texture.target == other.texture.target and
                self.texture.id == other.texture.id and
                self.blend_src == other.blend_src and
                self.blend_dest == other.blend_dest)

    def __hash__(self) -> int:
        return hash((self.program, self.parent,
                     self.texture.id, self.texture.target,
                     self.normal_texture.id, self.normal_texture.target,
                     self.blend_src, self.blend_dest))



class SpriteWithLighting(Sprite):
    group_class: SpriteWithLightingGroup = SpriteWithLightingGroup
    
    def __init__(self, img, norm, x = 0, y = 0, z = 0, blend_src = ..., blend_dest = ..., batch = None, group = None, subpixel = False, program = None):
        self._normal_texture = norm.get_texture()
        super().__init__(img, x, y, z, blend_src, blend_dest, batch, group, subpixel, program)
        
        
    def _create_vertex_list(self):
        self._vertex_list = self.program.vertex_list_indexed(
            4, GL_TRIANGLES, [0, 1, 2, 0, 2, 3], self._batch, self._group,
            position=('f', self._get_vertices()),
            colors=('Bn', self._rgba * 4),
            translate=('f', (self._x, self._y, self._z) * 4),
            scale=('f', (self._scale * self._scale_x, self._scale * self._scale_y) * 4),
            rotation=('f', (self._rotation,) * 4),
            tex_coords=('f', self._texture.tex_coords))

    @staticmethod
    def _read_file(path: str):
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()
    
    @classmethod
    def get_default_program(self):
        path = str(ASSET_DIR) + '/shaiders/cell_sprite'
        vertex_source = self._read_file(path + '.vert')
        fragment_source = self._read_file(path + '.frag')
        return pyglet.gl.current_context.create_program((vertex_source, 'vertex'),
                                                    (fragment_source, 'fragment'))

    def get_sprite_group(self):
        return self.group_class(self._texture, self._normal_texture, self._blend_src, self._blend_dest, self._program, self._user_group)
    
    

    
    
default_cell_asset_manager = CellAssetManager() 
from tcg.resource_manager import CellAssetManager as _CellAssetManager 
asset_manager = _CellAssetManager()
asset_manager.load_materials()

from typing import Protocol

class ICellView(Protocol):
    def _setup(self):
        """Создание"""

    def update(self):
        """Обновление"""

    
class CellView:
    SENSOR_GROUP = Group(order=0)
    HIDE_GROUP = Group(order=5)
    BODY_GROUP = Group(order=10)
    PARTICLE_GROUP = Group(order=20)

    def __init__(self, cell_model: CellModel, batch=None):
        self.model = cell_model
        self.batch = batch or Batch()
        self.hide = 0

        self._setup()
        
        self.row, self.col = cell_model.position
        
        self.display = Rectangle(PAD*2,PAD*2, 2*(TILE_SIZE-PAD-PAD), 2*(TILE_SIZE-PAD-PAD),
                                 color=(0,0,0), batch=self.render_batch , group=self.SENSOR_GROUP, 
                                 blend_dest=blend_dest, blend_src=blend_src)

        # self.body = SpriteWithLighting(img_body, img_body_nm, 0, 0, batch=self.render_batch, group=self.BODY_GROUP,
        #                   blend_dest=blend_dest, blend_src=blend_src, program=SpriteWithLighting.get_default_program())
        self.body = Sprite(img_body, 0, 0, batch=self.render_batch, group=self.BODY_GROUP,
                           blend_dest=blend_dest, blend_src=blend_src)
        
        self.body.scale = 2
        self.sides = []
        self.sensor = None
        self.result = None
        
        
    
    def _setup(self):
        self.render_batch = Batch()
        self.texture = pyglet.image.Texture.create(TILE_SIZE*2, TILE_SIZE*2,)# min_filter=GL_NEAREST, mag_filter=GL_NEAREST)
        self.fbo = pyglet.image.Framebuffer()
        self.fbo.attach_texture(self.texture)
        self.result = None
    
    def render_sides(self):
        for side in self.sides:
            side.delete()
        self.sides.clear()
        
        f_side = 0
        
        for cell in self.model.outgoing_links:
            f_side |= get_side(self.model, cell)
        for cell in self.model.outgoing_links:
            f_side |= get_side(self.model, cell, 2) << 4
        
        row, col = self.model.position
        
        x, y = TILE_SIZE * col, TILE_SIZE * row
        xx, yy = x + TILE_SIZE , y + TILE_SIZE,

        blend_dest = GL_ONE_MINUS_SRC_ALPHA
        blend_src = GL_SRC_ALPHA

        self.sides = [Sprite(IMG[index], 0,0,
                              batch=self.render_batch, group=self.PARTICLE_GROUP,
                              blend_dest=blend_dest, blend_src=blend_src) \
            for index, side in enumerate(SIDES) if (side & f_side) == side]
        if RULES.WALLS:
            WALL_COLOR = (48,24,7)
            self.walls = []
            pad = PAD / 2
            if not (N2N & f_side):
                self.walls.append(Rectangle(x-pad, yy-pad, TILE_SIZE+2*pad, pad*2, batch=self.batch, color=WALL_COLOR))
            if not E2E & f_side:
                self.walls.append(Rectangle(xx-pad, y-pad, pad*2, TILE_SIZE+2*pad, batch=self.batch, color=WALL_COLOR))
            if not S2S & f_side:
                self.walls.append(Rectangle(x-pad, y-pad, TILE_SIZE+2*pad, pad*2, batch=self.batch, color=WALL_COLOR))
            if not W2W & f_side:
                self.walls.append(Rectangle(x-pad, y-pad, pad*2, TILE_SIZE+2*pad, batch=self.batch, color=WALL_COLOR))
            
        for s in self.sides:
                s.scale = 2
                
    def goast(self):
        if not GOAST:
            return
        
        for s in self.sides:
            s.opacity = OPACITY
        self.body.opacity = OPACITY
        if self.sensor:
            self.sensor.opacity = OPACITY
        self.display.opacity = OPACITY        
           
    def render_sensor(self):

        if self.sensor is not None:
            self.sensor.delete()
        
        row, col = self.model.position
        cx, cy = col*TILE_SIZE + TILE_SIZE/2, row*TILE_SIZE + TILE_SIZE/2
        
        blend_dest = GL_ONE_MINUS_SRC_ALPHA
        blend_src = GL_SRC_ALPHA
        
        if settings.sensor_type:
            lim_power = self.model.lim_power() or float('inf')
            progress = self.model.power / lim_power
            self.sensor = Sector(32*2,32*2, TILE_SIZE/3*2, None,-360*progress, start_angle=90,
                                color=(*get_color(self.model.owner)[:3], 255), 
                                group=self.SENSOR_GROUP, batch=self.render_batch,
                                blend_dest=blend_dest, blend_src=blend_src)
            
        else:
            self.sensor = Label(str(self.model.power), 32*2,32*2+2, anchor_x='center', anchor_y='center', 
                               color=(*get_color(self.model.owner)[:3], 255), font_size=11*2, weight='bold',dpi=96,
                               group=self.SENSOR_GROUP, batch=self.render_batch)
            self._hider_frame = Box(32,32, 32, 32,self.hide,color=(0,0,0),batch=self.batch,group=self.HIDE_GROUP)
    
    def update(self):
        if self.sensor is None:
            return
        self.goast()
        if RULES.is_hide(self.model):
            if settings.sensor_type:
                self.sensor.angle = -360
            else:
                self.sensor.text = '?'
            self.sensor.color = (*get_color(Energy.OTHER)[:3], 255)
        else:
            if settings.sensor_type:
                lim_power = self.model.lim_power() or float('inf')
                progress = self.model.power / lim_power
                self.sensor.angle = -360*progress
            else:
                self.sensor.text = str(self.model.power)
            self.sensor.color = (*get_color(self.model.owner)[:3], 255)
            # self._hider_frame = Box(32+16,32+16,64-32,64-32,self.hide,color=(0,)*3,batch=self.render_batch,group=self.HIDE_GROUP)
    
            
        # Устанавливаем opacity для всех элементов

        self.render()

    def render(self):
        return
        self.fbo.bind()
        glClearColor(0,0,0,0)
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        self.render_batch.draw()
        self.fbo.unbind()
        row, col = self.model.position
        
        if self.result:
            self.result.delete()
            
        self.result = SpriteWithLighting(self.texture.get_texture(), img_body_nm, col*TILE_SIZE, row*TILE_SIZE, batch=self.batch, program=SpriteWithLighting.get_default_program(), blend_dest=blend_dest, blend_src=blend_src)
        #self.result = Sprite(self.texture, col*TILE_SIZE, row*TILE_SIZE, batch=self.batch)
        self.result.scale = 1/2
        self.result.opacity = 255
        self.result.visible = False
        
    def new_view(self, create, mat):
        return create(material=mat, batch=self.batch, tile=1, pos=(self.col,self.row), color=self.sensor.color, value=self.sensor.text)
        
    def destroy(self):
        self.body.delete()
        self.display.delete()
        if self.sensor is not None:
            self.sensor.delete()
        for side in self.sides:
            side.delete()

    def draw(self):
        self.batch.draw()

class CellViewNew(ICellView):
    def __init__(self, cell_model: CellModel, batch=None):
        self.model = cell_model
        self.batch = batch

        self._setup()

    def _setup(self):
        asset_manager.batch = self.batch

        row, col = self.model.position
        x = TILE_SIZE * col
        y = TILE_SIZE * row

        self._setup_body(x, y)
        self._setup_display(x, y)
        
        self._setup_sides(x, y)
        self._setup_sensor(x, y)

    def _setup_body(self, x, y):
        self.casing = asset_manager.create.casing.new()
        self.casing.place(x + HALF_PAD, y + HALF_PAD)

        self.rivets = list()
        for i, j in [[0, 0], [1, 0], [0, 1], [1, 1]]:
            rivet = asset_manager.create.rivet.new()
            rivet.position = (
                x + RIVER_GAP + i * (TILE_SIZE - RIVER_GAP*2 - asset_manager.config.rivet_d),
                y + RIVER_GAP + j * (TILE_SIZE - RIVER_GAP*2 - asset_manager.config.rivet_d)
                )
            self.rivets.append(rivet)

    def _setup_display(self, x, y):
        self.display_casing = asset_manager.create.display_casing.new()
        self.display_casing.place(x + DISPLAY_POS, y + DISPLAY_POS)

        self.display = asset_manager.create.display.new()
        self.display.position = (x + DISPLAY_POS + 2, y + DISPLAY_POS + 2)

    def _setup_sides(self, x, y):
        xx, yy = x + TILE_SIZE , y + TILE_SIZE
        self.sides = list()

        f_side = 0
        
        for cell in self.model.outgoing_links:
            f_side |= get_side(self.model, cell)
        for cell in self.model.outgoing_links:
            f_side |= get_side(self.model, cell, 2) << 4
        
        for index, side in enumerate(SIDES):
            if (side & f_side) != side:
                continue
            
            row, col, rot, fmt = ARROW_ATTR[index]        

            pad = asset_manager.config.arrow_pad
            size = (CELL_GRID - asset_manager.config.arrow_size) / 2
            align = pad / 2 + size

            arrow_casing = asset_manager.create.arrow_casing.new()
            arrow_casing.place(
                x + HALF_PAD + col * (CELL_GRID - 1) + 3,
                y + HALF_PAD + row * (CELL_GRID - 1) + 3
                )
            
            arrow = asset_manager.create.arrow.new()
            arrow.position = (
                x + HALF_PAD + col * (CELL_GRID - 1) + 3 + pad,
                y + HALF_PAD + row * (CELL_GRID - 1) + 3 + pad
                )
            arrow.rotation = rot

            self.sides.extend([arrow_casing, arrow])
        
        if RULES.WALLS:
            self._setup_walls(x, xx, y, yy, f_side)
    
    def _setup_walls(self, x, xx, y, yy, f_side):
        self.walls = list()
        pad = PAD / 2

        WALL_COLOR = (48,24,7)
        
        if not (N2N & f_side):
            self.walls.append(self._build_wall(x-pad, yy-pad, TILE_SIZE+2*pad, pad*2,))
        if not E2E & f_side:
            self.walls.append(self._build_wall(xx-pad, y-pad, pad*2, TILE_SIZE+2*pad,))
        if not S2S & f_side:
            self.walls.append(self._build_wall(x-pad, y-pad, TILE_SIZE+2*pad, pad*2, ))
        if not W2W & f_side:
            self.walls.append(self._build_wall(x-pad, y-pad, pad*2, TILE_SIZE+2*pad,))

    
    def _build_wall(self, x, y, w, h):
        wall = asset_manager.create.wall.new()
        remap = 64
        wall.position = x, y, 10
        wall.scale = w, h
        wall.tileing = w/remap, h/remap
        wall.offset = x*remap, y*remap
        return wall

    def _setup_sensor(self, x, y):
        self.content = asset_manager.create.content.new()
        self.content.position = (x + DISPLAY_POS + 2, y + DISPLAY_POS + 2)
        self.render_sensor()

    def update(self):
        self.render_sensor()

    def new_view(self, create, mat):
        return 

    def render_sides(self):
        for side in self.sides:
            side.delete()
        self.sides.clear()

        row, col = self.model.position
        x = TILE_SIZE * col
        y = TILE_SIZE * row

        self._setup_sides(x, y)
    
    def render_sensor(self):
        x, y = asset_manager.content_atlas.get(str(self.model.power))
        self.content.offset = x, y
        self.content.color = self.model.owner.get_color()
    
    
class Cell:
    def __init__(self, position, batch):
        self.model = CellModel(position)
        self.view = CellViewNew(self.model, batch)
        
    def delete(self):
        self.model.delete()
        self.view.destroy()

    def render(self):
        self.view.render_sides()
        self.view.render_sensor()
        self.view.update()
        
    def __repr__(self):
        return str(self.model)

    
class CloseCellModel(CellModel):
    def hit(self, position=None, owner=None):
        return None
            
    def is_considered(self):
        return 

class CloseCellView(CellView):
    def __init__(self, cell_model, batch=None):
        self.model = cell_model
        self.batch = batch or Batch()
        
        self._setup()
        
        row, col = 2,2
        self.display = Rectangle(2*PAD, 2*PAD, 2*TILE_SIZE-PAD*4, 2*TILE_SIZE-PAD*4,
                                 color=(0,0,0,255), batch=self.render_batch, group=self.SENSOR_GROUP)
        self.body = Sprite(img_close_body,0,0, batch=self.render_batch, group=self.BODY_GROUP)
        self.body.scale=2
        self.sides = []
        self.sensor = None
        

class CloseCell(Cell):
    def __init__(self, position, batch):
        self.model = CloseCellModel(position)
        self.view = CloseCellView(self.model, batch)
        
class VoidCellView(CellView):
    def render_sensor(self):

        VOID_COLOR = [31]*3
        
        if self.sensor is not None:
            self.sensor.delete()
        
        row, col = 0,0
        cx, cy = col*TILE_SIZE + TILE_SIZE/2, row*TILE_SIZE + TILE_SIZE/2
        
        if settings.sensor_type:
            lim_power = self.model.lim_power() or float('inf')
            progress = self.model.power / lim_power
            self.sensor = Sector(32*2,32*2, TILE_SIZE/3*2, None, 0, start_angle=90,color=VOID_COLOR, group=self.SENSOR_GROUP, batch=self.render_batch)
        else:
            self.sensor = Label("X", 32*2,32*2+2, anchor_x='center', anchor_y='center', 
                               color=VOID_COLOR, font_size=11*2, weight='bold',dpi=96,
                               group=self.PARTICLE_GROUP, batch=self.render_batch)
            
    def update(self):
        self.goast()
        self.render()
    
    
        
class VoidCellModel(CloseCellModel):
    def charge(self, owner, amount=1):
        return 
    def is_full(self):
        return 
    def link(self, other):
        return 
    
class VoidCell(Cell):
    def __init__(self, position, batch):
        self.model = VoidCellModel(position)
        self.view = VoidCellView(self.model, batch)
        

class ProtectedCellModel(CellModel):
    def __init__(self, position):
        super().__init__(position)
        self.owner = Energy.OTHER

    def hit(self, position=None, owner=None):
        owner = owner or self.owner
        position = position or self.position
        return self.position == position and (self.owner in (owner,))

    def fill(self):
        super().fill()
        if not self.power:
            self.owner = Energy.OTHER
            

class ProtectedCell(Cell):
    def __init__(self, position, batch):
        self.model = ProtectedCellModel(position)
        self.view = CellView(self.model, batch)

class MagicCellModel(CellModel):
    port = dict()
    origin: CellModel

    def __init__(self, position, port=0):
        self.origin = self.port.get(port)
        if self.origin is None:
            self.origin = CellModel(position)
            self.origin.shadow = []
            self.port[port] = self.origin            
        super().__init__(position)
        self.origin = self.port.get(port)
        self.origin.shadow.append(self)
        self.reacted = False
    
    @property
    def owner(self):
        return self.origin.owner
    
    @property
    def power(self):
        return self.origin.power
    
    @owner.setter
    def owner(self, value):
        self.origin.owner = value
        
    @power.setter
    def power(self, value):
        self.origin.power = value
    
    def fill(self):
        self.reacted = False
        self.power += self.input_power
        self.input_power = 0
        if not any([cell.reacted for cell in self.origin.shadow]):
            self.owner = (self.owner if self.input_owner is None else self.input_owner) if self.power else Energy.NEUTRAL
            self.input_owner = None
    
    def reaction(self):
        self.reacted = True
        if self.is_full():
            if all([cell.reacted for cell in self.origin.shadow]):
                self.power = 0 
            for cell in self.outgoing_links:
                cell.charge(self.owner)
            
    
    def lim_power(self):
        return sum([len(out.outgoing_links) for out in self.origin.shadow])
    
    def delete(self):
        super().delete()
        self.origin.shadow.remove(self)
            

class MagicCellView(CellView):
    port = dict()
    
    def __init__(self, cell_model, batch=None, port=0):
        self.model = cell_model
        self.batch = batch or Batch()
        
        self._setup()
        
        row, col = 0,0
        self.display = Rectangle(col*TILE_SIZE+PAD*2, row*TILE_SIZE+PAD*2, TILE_SIZE*2-PAD*2*2, TILE_SIZE*2-PAD*2*2,
                                 color=(0,0,0,255), batch=self.render_batch, group=self.SENSOR_GROUP)
        self.body = Sprite(img_magic_body, col*TILE_SIZE, row*TILE_SIZE, batch=self.render_batch, group=self.BODY_GROUP)
        self.body.scale = 2
        GAP = 2 * 4
        self.port_color = Box(PAD*2 - GAP, PAD*2- GAP, (TILE_SIZE-PAD*2)*2 +  2*GAP, (TILE_SIZE-PAD*2)*2+  2*GAP, thickness=20,
                                 color=self.get_port_color(port), batch=self.render_batch, group=self.SENSOR_GROUP)
        self.sides = []
        self.sensor = None
        
        self.my_port = port
        origin = self.port.get(port)
        if origin is None:
            self.port[port] = [self]
        else:
            self.port[port].append(self)

    def destroy(self):
        super().destroy()
        self.port_color.delete()
        self.port[self.my_port].remove(self)
        
    def update(self):
        #return super().update()
        for cell in self.port[self.my_port]:
            CellView.update(cell)
    
    @staticmethod
    def get_port_color(port):
        r, g, b = hsv_to_rgb(port/255, .9, 1)
        return int(r * 255), int(g * 255), int(b * 255)

class MagicCell(Cell):   
    def __init__(self, position, batch, port=0):
        self.model = MagicCellModel(position, port)
        self.view = MagicCellView(self.model, batch, port)

class MagicCellPortA(MagicCell):
    def __init__(self, position, batch, port=0):
        super().__init__(position, batch, port)
        
class MagicCellPortB(MagicCell):
    def __init__(self, position, batch, port=85):
        super().__init__(position, batch, port)

class MagicCellPortC(MagicCell):
    def __init__(self, position, batch, port=170):
        super().__init__(position, batch, port)

class MagicCellPortD(MagicCell):
    def __init__(self, position, batch, port=42):
        super().__init__(position, batch, port)
        
class MagicCellPortE(MagicCell):
    def __init__(self, position, batch, port=128):
        super().__init__(position, batch, port)

class MagicCellPortF(MagicCell):
    def __init__(self, position, batch, port=213):
        super().__init__(position, batch, port)

class LogicCellModel(CellModel):
    def is_full(self):
        return self.owner != Energy.NEUTRAL and self.power != 0
    
    def reaction(self):
        if self.power >= self.lim_power():
            self.power = 0
            for cell in self.outgoing_links:
                cell.charge(self.owner)
        else:
            self.power = 0
            
class LogicCell(Cell):
    def __init__(self, position, batch):
        self.model = LogicCellModel(position)
        self.view = CellView(self.model, batch)
    

TYPE_CELL = [Cell, CloseCell, VoidCell, ProtectedCell,
             MagicCellPortA, MagicCellPortB, MagicCellPortC, MagicCellPortD, MagicCellPortE,MagicCellPortF, LogicCell]
