from math import sin, radians, pi, cos
from core.graphics import (
    Material,
    ResourcePool,
    Visual,
    ModifierVertex,
    Rect,
    Geometry,
    Polygon,
    Circle,
    Ring,
    Pool
    )
from pyglet.shapes import Rectangle, Box
from dataclasses import dataclass, field
from typing import Protocol
from pyglet.graphics import Batch, Group
from pyglet.image import Texture, Framebuffer
from pyglet.image.atlas import TextureAtlas
from pyglet.gl import (
    GL_LINEAR,
    glClearColor, 
    glClear,
    GL_COLOR_BUFFER_BIT,
    GL_DEPTH_BUFFER_BIT,
    GL_ONE
    )
from pyglet.text import Label
from pyglet.font.base import Font
from pyglet.sprite import Sprite
from pyglet import resource
from game.Electric_effect import Area, Sphere

@dataclass
class Config:
    asset_dir: str
    texture_size: int
    tile_size: int
    cell_gap: int
    arrow_size: int
    arrow_pad: int
    rivet_d: int
    rivet_s: int
    display_board: int
    golden_color: tuple[int, int, int]

    dark_color: tuple[int, int, int]
    display_color: tuple[int, int, int]

    @property
    def cell_size(self):
        return self.tile_size - self.cell_gap 
    
    @property
    def arrow_casing_size(self):
        return 2*self.arrow_pad + self.arrow_size
    
    @property
    def display_size(self):
        return self.cell_size / 3 - self.display_board * 2

UPDATE_DELAY = 1 / 3 / 1

class CellAssetManager:
    _max_order = 0
    _order_gap = 10

    def __init__(self, config=None):
        self.config = config or self._get_default_config()

        self._setup_groups()

        self.cell_pool: ResourcePool = ResourcePool()
        self.cell_array: int = self.cell_pool.new_array(1024, 1024)

        self.materials = dict()
        self.sounds = dict()
        self.batch = None
        self.pool = Pool()
        self.content_atlas = DisplayContentAtlas(self)
        self.create = CellViewComponentsFactory(self)

    def load_sounds(self):
        self.sounds.update(
            {
                name: self._load_sound(file)
                for name, file in (
                    ('reaction', 'boom'),
                    ('click', 'button'),
                    ('warn', 'error'),
                    ('start', 'start'),
                    ('game_over', 'win')
                )
            }
        )
    
    def blink_effect(self, row, col, color=(250, 10, 10, 0)):
        tile = self.config.tile_size
        gap = self.config.cell_gap
        size = self.config.cell_size
        
        return Rectangle(
            x=tile*col+gap/2,
            y=tile*row+gap/2,
            width=size,
            height=size,
            color=color,
            batch=self.batch,
            group=self.EFFECT_GROUP2
        )
    
    def electric_area_effect(self, row, col, color) -> Area:
        tile = self.config.tile_size
        gap = self.config.cell_gap
        size = self.config.cell_size
        return Area(
            x=tile*col+gap/2,
            y=tile*row+gap/2,
            width=size,
            height=size,
            color=color,
            batch=self.batch,
            group=self.PARTICLE_GROUP
        )
    
    def electric_missile_effect(self, row, col, color):
        tile = self.config.tile_size
        gap = self.config.cell_gap
        size = self.config.cell_size
        return Sphere(
            x=tile*col+tile/2,
            y=tile*row+tile/2,
            radius=1,
            segments=16,
            color=color,
            batch=self.batch,
            group=self.PARTICLE_GROUP2
        )
    
    def selection_effect(self, row, col, color=(250, 250, 250, 255)):
        tile = self.config.tile_size
        gap = self.config.cell_gap
        size = self.config.cell_size
        
        return (Rectangle(
            x=tile*col+gap/2,
            y=tile*row+gap/2,
            width=size,
            height=size,
            color=color,
            batch=self.batch,
            group=self.EFFECT_GROUP
        ), [float(tile*col+gap/2), float(tile*row+gap/2), float(size), float(size)])
    
    def _load_sound(self, name: str):
        try:
            return resource.media(f'audio/{name}.wav', streaming=False)
        except Exception as er:
            return resource.media(f'audio/error.wav', streaming=False)
    
    @classmethod
    def _get_next_group(cls) -> int:
        current = cls._max_order
        cls._max_order += cls._order_gap
        return current

    def _setup_groups(self):
        self.EFFECT_GROUP = Group(order=self._get_next_group())
        self.CASING_GROUP = Group(order=self._get_next_group())
        self.RIVET_GROUP = Group(order=self._get_next_group())
        self.CASING_GROUP2 = Group(order=self._get_next_group())
        self.ARROW_GROUP = Group(order=self._get_next_group())
        self.PARTICLE_GROUP = Group(order=self._get_next_group())
        self.MODIFIER_GROUP = Group(order=self._get_next_group())
        self.DISPLAY_GROUP = Group(order=self._get_next_group())
        self.DISPLAY_GROUP2 = Group(order=self._get_next_group())
        self.CASING_GROUP3 = Group(order=self._get_next_group())
        self.PARTICLE_GROUP2 = Group(order=self._get_next_group())
        self.EFFECT_GROUP2 = Group(order=self._get_next_group())
        self.row_groups: list[int, Group] = []
        
    def _get_default_config(self):
        return Config(
            asset_dir='graphics/',
            texture_size=1024,
            tile_size=64,
            cell_gap=16,
            dark_color= (80, 80, 80),
            rivet_d=6,
            rivet_s=12,
            arrow_size=8,
            arrow_pad=2,
            display_color=(10, 10, 10),
            display_board=2,
            golden_color=(180, 145, 95)
        )

    def load_materials(self):
        """Загружаем все необходимые материалы"""
        self.materials['main'] = self._load_material('metal_1')
        self.materials['wall'] = self._load_material('brick')
        self.materials['glow'] = Material(
            packed0=self.content_atlas.atlas.z,
            pool=self.cell_pool,
            array=self.cell_array,
            glow=Material.default_glow(1024, 1024, 1.0)
        )

    def mipmap(self):
        from pyglet.gl import glBindTexture, GL_TEXTURE_2D_ARRAY, glGenerateMipmap
        tx = self.cell_pool.get_array(self.cell_array)
        glBindTexture(tx.target, tx.id)
        glGenerateMipmap(GL_TEXTURE_2D_ARRAY)

    def _load_material(self, name: str):
        """Загружаем конкретный материал"""
        return Material.auto_load_material(
            self.config.asset_dir, name,
            'png', self.config.texture_size,
            self.cell_pool, self.cell_array)
    
    def create_pools(self):
        self.pool = CellViewComponentPools(self)

class CellViewComponentFactory(Protocol):
    master: 'CellViewComponentPools'

    def __init__(self, master):
        self.master = master

    def new(self):
        """Создание нового vao для данного компонента"""

class CellViewComponentPool:
    def __init__(self, factory = None):
        self.pool = list()
        self.active = list()
        self.factory = factory
        self.filling_count = 0

    def new(self):
        vao: Visual = self.factory.new()
        vao.visible = False
        return vao 

    def allocate(self, value: int):
        self.pool.extend([self.new() for _ in range(value)])
        self.active.extend([0]*value)

    def create(self, data: dict=None):
        if self.filling_count >= len(self.pool):
            self.allocate(max(8, len(self.pool) >> 1))

        free_index = self.active.index(0)
        self.active[free_index] = 1
        self.filling_count += 1
        return self.pool[free_index]

    def compress(self):
        active = []
        empty = []
        for vao, use in zip(self.pool, self.active):
            if use:
                active.append(vao)
            else:
                empty.append(vao)
        
        self.pool[:len(active)] = active
        self.pool[len(active):] = empty

    def free(self, lim: int = None):
        lim = lim or len(self.active.count(0))
        while lim and not self.active[-1]:
            self.active.pop()
            self.pool.pop().delete()
            lim -= 1
        self.filling_count = len(self.active)

    def delete(self, vao):
        if vao in self.pool:
            index = self.pool.index(vao)
            self.active[index] = 0
            self.filling_count -= 1
            vao.visible = False

from string import ascii_uppercase, digits
VALID_TEXT = list(ascii_uppercase + digits + '?')

class OnRenderDraw:
    _x: float
    _y: float
    _opacity: float
    
    def __init__(self, *objs):
        self._x = 0
        self._y = 0
        self._opacity = 255
        self.batch = Batch()
        self.objs = list(objs)
        for o in objs:
            o.batch = self.batch

    @property   
    def opacity(self):
        return self._opacity 

    @property
    def x(self):
        return self._x
    
    @property
    def y(self):
        return self._y
    
    @x.setter
    def x(self, new):
        rx = self._x
        self._x = new
        for o in self.objs:
            o.x = o.x - rx + new
    
    @y.setter
    def y(self, new):
        ry = self._y
        self._y = new
        for o in self.objs:
            o.y = o.y - ry + new

    @opacity.setter
    def opacity(self, new):
        self._opacity = new
        for o in self.objs:
            o.opacity = new

    def draw(self):
        self.batch.draw()

class ToughRingFactory(CellViewComponentFactory):
    def new(self):
        board = 2
        height = 0
        size = asset_manager.config.cell_size
        ring_size = size-2*board - asset_manager.config.arrow_casing_size/2 - 2
        dark = asset_manager.config.dark_color
        material = self.master.asset_manager.materials.get('main')
        size = self.master.asset_manager.config.cell_size
        return Visual(
            material=material,
            geometry=Geometry(
                shape=Ring(ring_size, None, (asset_manager.config.arrow_casing_size/2)/ring_size),
                scale=(ring_size, ring_size),
                translate=((size-ring_size)/2, (size-ring_size)/2, height)
            ),
            modifier=ModifierVertex(
                normal=(0, 0, 1),
                color=dark
            ),
            batch=asset_manager.batch, group=asset_manager.CASING_GROUP
        )

class CloseGrid:
    def __init__(self, size: float, width: float, material: Material, batch: Batch, group: Group, col_count:int=4):
        self.visuals = []
        self.position = []
        lb_gap = (asset_manager.config.tile_size - size) / 2
        gap = (size - (width * col_count)) / (col_count+1)
        for col in range(col_count):
            v = Visual(
            material=material,
            geometry=Geometry(
                shape=Rect(),
                scale=(width, size),
                translate=(lb_gap+gap, lb_gap, 0)
            ),
            modifier=ModifierVertex(
                normal=(0.5, 0, 1),
                color=asset_manager.config.dark_color
            ),
            batch=batch, group=group
        )
            self.visuals.append(v)
            self.position.append((lb_gap+(gap+width)*col+gap, lb_gap, 0, 4))

    def place(self, x, y):
        """Разместить этот элемент от точки x, y"""
        for v, p in zip(self.visuals, self.position):
            sx, sy, sz, *k = p
            k = k[0] if k else 4 
            v._vertex_list.translate[:] = (sx + x, sy + y, sz) * k # HACK
            v._vertex_list.aNormal[:] = [-0.4, 0, 1, 0.4, 0, 1, 0.4, 0, 1, -0.4, 0, 1]

    def delete(self):
        for v in self.visuals:
            v.delete()

    @property
    def color(self):
        return self.visuals[0].color

    @color.setter
    def color(self, value):
        for v in self.visuals:
            v.color = value

    def set_transparent(self, undo=True):
        for v in self.visuals:
            v: Visual
            r,g,b,a = v.color
            v.color = r,g,b,int(a*0.9) if not undo else 255

class CloseGridFactory(CellViewComponentFactory):
    def new(self):
        return CloseGrid(
            self.master.asset_manager.config.cell_size / 3- asset_manager.config.display_board*1.5, 1.5, self.master.asset_manager.materials.get('main'),
            self.master.asset_manager.batch, self.master.asset_manager.CASING_GROUP3
        )

class DisplayContentAtlas:
    def __init__(self, asset_manager: CellAssetManager):
        self.asset_manager = asset_manager
        self.content: dict[str, tuple[int, int, int]] = dict()
        self.x = self.y = 0
        self.board = 2
        self.display_size = 12
        self.atlas = self.asset_manager.cell_pool.add_map(
            Texture.create(1024, 1024),
            self.asset_manager.cell_array
            )
        self.test = Texture.create(1024, 1024)
        
        self.fbo = Framebuffer()
        self.temp = Texture.create(self.display_size * 4, self.display_size * 4)
        self.fbo.attach_texture(self.temp)
        self.overflow = False

    def _default_content(self):
        return (0, 0) if self.overflow else None
        
    def get(self, content: str):
        target = self.content.get(content, self._default_content())
        if target is None:
            x, y = self.x, self.y
            self.render(content)
            self.content[content] = target = (x, y)
        return target

    def _get_display_content(self, content):
        scale = 4

        # if content == '0':
        #     content = 'С'
        # if content == '1':
        #     content = 'У'
        # if content == '2':
        #     content = 'К'
        # if content == '3':
        #     content = 'А'
        # if content == '4':
        #     content = '%'

        if content in VALID_TEXT or 1:
            label = Label(
                text=content,
                color=(127, 127, 127),
                font_size=self.display_size * scale,
                weight='bold',
                anchor_x='center',
                anchor_y='center',
                dpi=92
            )
            texture = label.get_as_texture(GL_LINEAR, GL_LINEAR)
            font = label.document.get_font()
            small_correct = font.descent
            width, height = texture.width, texture.height

            size = max(width, height + small_correct * 2)
            remap = size / self.display_size
            padx = (size - width) / 2 / remap * scale
            pady = (size - height) / 2 / remap * scale + (1 if padx else 0) + 0.5

            display = Sprite(texture, padx, pady)
            display.scale_x = 1 / remap * scale
            display.scale_y = 1 / remap * scale

        return display

    def render(self, content):
        display = self._get_display_content(content)

        self.fbo.bind()
        glClearColor(0, 0, 0, 0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # from pyglet.shapes import Box
        # Box(0, 0, 48, 48, 1, (250, 10, 10)).draw()

        x = display.x
        y = display.y 

        dg = [[-1,-1,40], [0,-1,100], [1,-1,40],
              [-1,0,100], [0,0,255], [1,0,100],
              [-1,1,40], [0,1,100], [1,1,40],
             ]
        dg = [[0, 0, 255]]

        dg = [[-1, -1, 45], [1, -1, 45], [-1, 1, 45], [1, 1, 45],
              [0, -1, 105], [-1, 0, 105], [1, 0, 105], [0, 1, 105],
              [0, 0, 255],
             ]

        for dx, dy, a in dg:
            display.x = x + dx * 4
            display.y = y + dy * 4
            display.opacity = a
            display.draw()

        self.fbo.unbind()
        
        self.add(self.temp.get_image_data())

    def add(self, texture):
        self.atlas.blit_into(texture, self.x, self.y, self.atlas.z)
        self.test.blit_into(texture, self.x, self.y, self.atlas.z)
        self.next()

    def next(self):
        size = self.display_size * 4 + self.board
        self.x += size
        if (self.x + size) >= 1024:
            self.x = 0
            self.y += size
            if (self.y + size) >= 1024:
                self.y = 0
                self.overflow = True
        

class Casing:
    def __init__(self, size: float, board: float, angle: float, material: Material, height: float, batch: Batch, group: Group, main: bool=False):
        self.visuals: list[Visual] = []
        self.position = []

        layout = [
            # p, size, norm 
            [0, board, -1],
            [board, size-2*board, 0],
            [size-board, board, 1]
        ]
        nl = sin(radians(angle))

        for i in range(3):
            for j in range(3):
                self._create_visual(
                    layout, i, j, nl, material, height, batch, group
                )
        if not main:
            return
        
        ring_size = size-2*board - asset_manager.config.arrow_casing_size/2 - 2
        dark = asset_manager.config.dark_color
        self.visuals.append(
            Visual(
            material=material,
            geometry=Geometry(
                shape=Ring(ring_size, None, (asset_manager.config.arrow_casing_size/2)/ring_size),
                scale=(ring_size, ring_size),
                translate=((size-ring_size)/2, (size-ring_size)/2, height)
            ),
            modifier=ModifierVertex(
                normal=(0, 0, 1),
                color=dark
            ),
            batch=batch, group=group
        )
        )
        self.position.append(((size-ring_size)/2, (size-ring_size)/2, height, self.visuals[-1]._geometry.count_vertexs))

    @property
    def color(self):
        return self.visuals[0].color
    
    @color.setter
    def color(self, new):
        for vc in self.visuals:
            vc.color = new

    def _create_visual(self, data: list, i: int, j: int, nl: float, mat: Material, z: float, batch: Batch, group: Group):
        x, w, nx = data[j]
        y, h, ny = data[i]
        v = Visual(
            material=mat,
            geometry=Geometry(
                scale=(w, h),
                translate=(x, y, z)
            ),
            modifier=ModifierVertex(
                normal=(nx, ny, nl),
            ),
            batch=batch, group=group
        )
        self.visuals.append(v)
        self.position.append((x, y, z))
        return v

    def place(self, x, y):
        """Разместить этот элемент от точки x, y"""
        for v, p in zip(self.visuals, self.position):
            sx, sy, sz, *k = p
            k = k[0] if k else 4 
            v._vertex_list.translate[:] = (sx + x, sy + y, sz) * k # HACK

    def delete(self):
        for v in self.visuals:
            v.delete()

    @property
    def visible(self):
        for v in self.visuals:
            v.visible = self.visible

    @visible.setter
    def visible(self, value):
        for v in self.visuals:
            v.visible = self.visible


class CellCasingFactory(CellViewComponentFactory):
    def new(self, main=False):
        return Casing(
            self.master.asset_manager.config.cell_size, 2, 45, self.master.asset_manager.materials.get('main'),
            0, self.master.asset_manager.batch, self.master.asset_manager.CASING_GROUP, main=main
        )

class ArrowFactory(CellViewComponentFactory):
    class Arrow:
        def __init__(self, size: float, gap: float, material: Material, height: float, batch: Batch, group: Group):
            pass

    def get_geometry(self):
        # size = self.master.asset_manager.config.arrow_size
        # return Ring(
        #     size/2, None, 2/(size/2) 
        # )

        return Polygon(
                    [3.5, 0],
                    [3.5, 5],
                    [0, 5],
                    [5, 10],
                    [10, 5],
                    [6.5, 5],
                    [6.5, 0]
                )

    def new(self):
        size = self.master.asset_manager.config.arrow_size
        dark = self.master.asset_manager.config.dark_color

        return Visual(
            material=self.master.asset_manager.materials.get('main'),
            geometry=Geometry(
                self.get_geometry(),
                scale=(size, size),
                anchor=(0.5, 0.5)
            ),
            modifier=ModifierVertex(
                color=dark
            ),
            batch=self.master.asset_manager.batch,
            group=self.master.asset_manager.ARROW_GROUP 
        )

class DisplayContentFactory(CellViewComponentFactory):
    def new(self):
        size = self.master.asset_manager.config.display_size
        return Visual(
            self.master.asset_manager.materials['glow'],
            Geometry(scale=(size, size),
                     anchor=(0.5, 0.5)),            
            ModifierVertex(
                tileing=(48 / 1024 / 1, 48 / 1024 / 1)
            ),
            batch=self.master.asset_manager.batch,
            group=self.master.asset_manager.DISPLAY_GROUP2 
        )

class RivetFactory(CellViewComponentFactory):
    class Rivet:
        pass

    def new(self):
        d = self.master.asset_manager.config.rivet_d
        rad = d / 2
        seg = self.master.asset_manager.config.rivet_s
        nl = 4

        rivet = Visual(
            material=self.master.asset_manager.materials.get('main'),
            geometry=Geometry(
                Circle(rad, seg + 1),
                scale=(d, d)
            ),
            batch=self.master.asset_manager.batch,
            group=self.master.asset_manager.RIVET_GROUP
        )
        tau = pi * 2 / seg
        v = [[cos(i * tau), sin(i * tau), nl] for i in range(seg)]
        rivet._vertex_list.aNormal[:] = [0, 0, nl] + sum(v, start=[])    
        
        return rivet

class ArrowCasingFactory(CellViewComponentFactory):
    def new(self):
        return Casing(
            self.master.asset_manager.config.arrow_casing_size, 1, 30, self.master.asset_manager.materials.get('main'),
            0, self.master.asset_manager.batch, self.master.asset_manager.CASING_GROUP2
        )
    
class DisplayCasingFactory(CellViewComponentFactory):
    def new(self):
        return Casing(
            self.master.asset_manager.config.cell_size / 3, 1, 30, self.master.asset_manager.materials.get('main'),
            0, self.master.asset_manager.batch, self.master.asset_manager.CASING_GROUP2
        )

class DisplayGlassFactory(CellViewComponentFactory):
    pass

class DisplayFactory(CellViewComponentFactory):
    def new(self):
        size = self.master.asset_manager.config.display_size

        return Visual(
            self.master.asset_manager.materials.get('main'),
            Geometry(scale=(size, size)),
            ModifierVertex(color=self.master.asset_manager.config.display_color),
            batch=self.master.asset_manager.batch,
            group=self.master.asset_manager.DISPLAY_GROUP
        )

class WallFactory(CellViewComponentFactory):
    def new(self):
        return Visual(
            self.master.asset_manager.materials.get('wall'),
            batch=self.master.asset_manager.batch,
            group=self.master.asset_manager.CASING_GROUP2
        )

class CellViewComponentsFactory:
    def __init__(self, asset_manager: CellAssetManager):
        self.asset_manager = asset_manager

        self.casing = CellCasingFactory(self)
        self.arrow_casing = ArrowCasingFactory(self)
        self.arrow = ArrowFactory(self)
        self.display_casing = DisplayCasingFactory(self)
        self.display = DisplayFactory(self)
        self.rivet = RivetFactory(self)
        self.content = DisplayContentFactory(self)
        self.wall = WallFactory(self)
        self.ring = ToughRingFactory(self)
        self.grid = CloseGridFactory(self)

class CellViewComponentPools:
    def __init__(self, asset_manager: CellAssetManager):
        self.asset_manager = asset_manager

        self.casing = CellViewComponentPool(CellCasingFactory(self))
        self.arrow_casing = CellViewComponentPool(ArrowCasingFactory(self))
        self.arrow = CellViewComponentPool(ArrowFactory(self))
        self.display_casing = CellViewComponentPool(DisplayCasingFactory(self))
        self.display = CellViewComponentPool(DisplayFactory(self))
        self.rivet = CellViewComponentPool(RivetFactory(self))
    

class RowGroup(Group):
    1

asset_manager = CellAssetManager()
asset_manager.load_materials()
asset_manager.load_sounds()
