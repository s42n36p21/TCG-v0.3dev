from typing import Tuple, Set, Iterable, List

from enum import Enum, auto
from abc import ABC, abstractmethod
from collections import Counter
from pyglet.graphics import Group
from core.Animator import Animation, CombinedEasing, Easing

from tcg.resource_manager import asset_manager, UPDATE_DELAY

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    pass
from tcg.context import Context
from tcg.players import Player
from tcg.rule import EnergyMixResolution
from random import random, randint


TILE_SIZE = asset_manager.config.tile_size
HALF_TILE_SIZE = TILE_SIZE / 2
PAD = asset_manager.config.cell_gap
HALF_PAD = PAD / 2
RIVER_GAP = HALF_PAD + 4
CELL_SIZE = TILE_SIZE - PAD
CELL_GRID = CELL_SIZE / 3
DISPLAY_POS = HALF_PAD + CELL_GRID
SELECTION_THICKNESS = 1

BUILD_WALLS = False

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

ARROW_ATTR = (
    #side = row col rot fmt rel_x rel_y
    [2, 1, 0, 0,  0, 1], # N 
    [1, 2, 90, 0,  1, 0], # E 
    [0, 1, 180, 0,  0,-1], # S 
    [1, 0, -90, 0, -1, 0], # W 
    [2, 1, 0, 1,  0, 1], # _2N 
    [1, 2, 90, 1,  1, 0], # _2E 
    [0, 1, 180, 1,  0,-1], # _2S 
    [1, 0, -90, 1, -1, 0], # _2W 
    [2, 1, 0, 2, 0, 1], # N2N 
    [1, 2, 90, 2, 1, 0], # E2E 
    [0, 1, 180, 2, 0,-1], # S2S 
    [1, 0, -90, 2, -1, 0], # W2W 
)

# ARROW_ATTR = [
#     [2, 1, 0, 0],
#     [1, 2, 90, 0],
#     [0, 1, 180, 0],
#     [1, 0, -90, 0],
# ]

def get_side(cell: 'CellModel', other: 'CellModel', dist=1):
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
    
class CellLink:
    _outgoing_links: List['Cell']
    _incoming_links: List['Cell']
    
    __slots__ = (
        '_outgoing_links',
        '_incoming_links'
    )
    
    def __init__(self):
        self._outgoing_links = list()
        self._incoming_links = list()
    
    @property
    def outgoing_links(self):
        return self._outgoing_links
    
    @property
    def incoming_links(self):
        return self._incoming_links
    
    @property
    def only_outgoing_links(self):
        return list(Counter(self.outgoing_links) - Counter(self.incoming_links))    
    
    @property
    def only_incoming_links(self):
        return list(Counter(self.incoming_links) - Counter(self.outgoing_links))
    
    @property
    def two_way_links(self):
        two_way_link = Counter(self.incoming_links) & Counter(self.outgoing_links)
        return list(two_way_link.elements())
    
    @property
    def partition_links(self):
        return (
            self.only_outgoing_links,
            self.only_incoming_links,
            self.two_way_links,
        )
    
    def __repr__(self):
        return str(dict(
            outgoing_links = [cell.model.index for cell in self.outgoing_links],
            incoming_links = [cell.model.index for cell in self.incoming_links]

        ))

from tcg.energy import Energy, EnergyStack

class CellModifier(Enum):
    VOID = auto()
    CLOSED = auto()
    TOUGH = auto()
    PROTECTED = auto()
    FACTORY = auto()
    LOGICAL = auto()
    MAGIC = auto()
    OBSOLETE = auto()
    UNKNOWN = auto()
    ERROR = auto()
    GOLD = auto()

class CellPropertys:
    def __init__(self):
        self.prop = set()

    def set(self, prop: 'CellModifier'):
        self.prop.add(prop)

    def reset(self, prop: 'CellModifier'):
        self.prop.discard(prop)

    def have(self, prop: 'CellModifier'):
        return prop in self.prop

    def many(self, props: list['CellModifier']):
            return set(props) <= self.prop 
    
class CellModel:
    index: int | None
    position: Tuple[int, int] | None
    owner: Energy
    power: int
    input_stack: EnergyStack
    links: CellLink
    modifier: CellPropertys

    __slots__ = (
        'index', 
        'position', 
        'owner', 
        'power', 
        'input_stack',
        'links',
        'modifier'
    )
    
    def __init__(self):
        self.index = None
        self.position = None
        self.owner = Energy.NEUTRAL
        self.power: int = 0
        self.input_stack = EnergyStack()
        self.links = CellLink()    
        self.modifier = CellPropertys()
    
    def delete(self):
        return
    
    def __repr__(self):
        return f'<{self.__class__.__name__} index="{self.index}" pos="{self.position}" owner="{self.owner}" power="{self.power}" input_energy="{self.input_stack}" links="{self.links}"/>'
    
    
class ICellView:
    pass

class CellView(ICellView):   
    def __init__(self, cell_model: CellModel):
        self.model = cell_model
        
        self.debug_shadow = 0 # HACK
        self.casing = None
        self.display_casing = None
        self.display = None
        self.content = None
        self.next_content = None
        self.ring = None
        self.grid = None
    
        self.rivets = []
        self.walls = []
        self.sides = []
        self.missile_spawn_trajectorys = []

    def hard_update(self):
        self.delete()
        self.render()
    
    def render(self):
        self._setup()

    def _setup(self):
        row, col = self.model.position
        col += self.debug_shadow
        
        x = TILE_SIZE * col
        y = TILE_SIZE * row

        self._setup_body(x, y)
        self._setup_display(x, y)
        
        self._setup_sides(x, y)
        self._setup_sensor(x, y)

        self._setup_modifyers(x, y)

    def _setup_modifyers(self, x, y):
        if self.model.modifier.have(CellModifier.VOID):
            original_owner = self.model.owner # HACK жеский костыль
            self.model.owner = Energy.OTHER
            self.display_sensor('X')
            self.model.owner = original_owner

        if self.model.modifier.have(CellModifier.CLOSED):
            self.grid = asset_manager.create.grid.new()
            self.grid.place(x, y)
            self.grid.set_transparent() 
        if self.model.modifier.have(CellModifier.TOUGH):
            self.ring = asset_manager.create.ring.new()
            ring_pad = (TILE_SIZE - (CELL_SIZE-2*2 - asset_manager.config.arrow_casing_size/2 - 2))/2
            self.ring.position = (x + ring_pad, y + ring_pad)
        if self.model.modifier.have(CellModifier.FACTORY):
            pass
        if self.model.modifier.have(CellModifier.LOGICAL):
            pass
        if self.model.modifier.have(CellModifier.GOLD):
            self.set_gold()

    def _setup_body(self, x, y):
        self.casing = asset_manager.create.casing.new(main=0) # NOTE HACK main=юзать кольцо 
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
        DEBUG = 0
        
        xx, yy = x + TILE_SIZE , y + TILE_SIZE
        center_x, center_y = x + TILE_SIZE / 2, y + TILE_SIZE / 2
        self.sides = list()
        self.missile_spawn_trajectorys = list()

        f_side = 0
        
        for cell in self.model.links.outgoing_links:
            d1f = get_side(self.model, cell)
            d2f = get_side(self.model, cell, 2) << 4
            
            f_side |= d1f | d2f
                        
            if not(d1f or d2f):
                row, col = cell.position
                self.missile_spawn_trajectorys.append(
                    (center_x, center_y, 
                     col * TILE_SIZE + HALF_TILE_SIZE,
                     row * TILE_SIZE + HALF_TILE_SIZE
                    )
                )
            
        for index, side in enumerate(SIDES):
            if (side & f_side) != side:
                continue
            
            row, col, rot, fmt, rel_x, rel_y = ARROW_ATTR[index]        

            pad = asset_manager.config.arrow_pad
            size = (CELL_GRID - asset_manager.config.arrow_size) / 2
            align = pad / 2 + size
            
            arrow_x = x + HALF_PAD + col * (CELL_GRID - 1) + 3
            arrow_y = y + HALF_PAD + row * (CELL_GRID - 1) + 3

            arrow_casing = asset_manager.create.arrow_casing.new()
            arrow_casing.place(arrow_x, arrow_y)
            
            arrow = asset_manager.create.arrow.new()
            arrow.position = (arrow_x + pad, arrow_y + pad)
            arrow.rotation = rot

            self.sides.extend([arrow_casing, arrow])
            
            row, col = self.model.position
            col += self.debug_shadow
            
            arrow_center_x = arrow_x + asset_manager.config.arrow_casing_size / 2
            arrow_center_y = arrow_y + asset_manager.config.arrow_casing_size / 2
            if 1:
                self.missile_spawn_trajectorys.append(
                    (arrow_center_x,
                    arrow_center_y,
                    (col + rel_x) * TILE_SIZE + HALF_TILE_SIZE,
                    (row + rel_y) * TILE_SIZE + HALF_TILE_SIZE
                    )
                )
        
        if DEBUG:
            from pyglet.shapes import Line, Circle
            for t in list(self.missile_spawn_trajectorys):
                a, b, c, d = t
                self.missile_spawn_trajectorys.append(
                    Line(a, b, c, d, thickness=5, batch=asset_manager.batch, group=asset_manager.EFFECT_GROUP2)
                )
                self.missile_spawn_trajectorys.extend([
                    Circle(a, b, radius=5, color=(250, 10, 10), batch=asset_manager.batch, group=asset_manager.EFFECT_GROUP2),
                    Circle(c, d, radius=5, color=(10, 10, 250), batch=asset_manager.batch, group=asset_manager.EFFECT_GROUP2)
                ])
            
        if BUILD_WALLS:
            self._setup_walls(x, xx, y, yy, f_side)

    def _setup_walls(self, x, xx, y, yy, f_side):
        self.walls = list()
        pad = HALF_PAD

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
        self.original_position = (x + DISPLAY_POS + 2, y + DISPLAY_POS + 2)
        
        self.content = asset_manager.create.content.new()
        self.content.position = (x + DISPLAY_POS + 2, y + DISPLAY_POS + 2)
        self.next_content= asset_manager.create.content.new()
        self.next_content.position = (x + DISPLAY_POS + 2, y + DISPLAY_POS + 2)
        self.render_sensor()
        self.next_content.visible = False

    def update(self):
        self.render_sensor()

    def new_view(self, create, mat):
        return 

    def render_sides(self):
        for side in self.sides:
            side.delete()
        self.sides.clear()

        row, col = self.model.position
        col += self.debug_shadow
        
        x = TILE_SIZE * col
        y = TILE_SIZE * row

        self._setup_sides(x, y)
    
    def render_sensor(self):
        x, y = asset_manager.content_atlas.get(str(self.model.power))
        self.content.offset = x, y
        self.content.color = self.model.owner.get_color()
    
    def render_next_sensor(self):
        x, y = asset_manager.content_atlas.get(str(self.model.power))
        self.next_content.offset = x, y
        self.next_content.color = self.model.owner.get_color()
        
    def display_sensor(self, text: str):
        x, y = asset_manager.content_atlas.get(str(text))
        self.content.offset = x, y
        self.content.color = self.model.owner.get_color()
    
    def delete_list(self, lst: list):
        for obj in lst:
            obj.delete()
        lst.clear()
    
    def delete(self):
        if self.casing is not None:
            self.casing.delete()
            self.casing = None
            
        if self.display_casing is not None:
            self.display_casing.delete()
            self.display_casing = None
            
        if self.display is not None:
            self.display.delete()
            self.display = None
            
        if self.content is not None:
            self.content.delete()
            self.content = None
        
        if self.next_content is not None:
            self.next_content.delete()
            self.next_content= None
            
        self.delete_list(self.rivets)
        self.delete_list(self.walls)
        self.delete_list(self.sides)

        if self.grid is not None:
            self.grid.delete()
        if self.ring is not None:
            self.ring.delete()

    def set_gold(self):
        golden_color = asset_manager.config.golden_color
        golden_dark_color = tuple((int(g/127*d) for g, d in zip(golden_color, asset_manager.config.dark_color)))

        self.casing.color = golden_color
        self.display_casing.color = golden_color
        for vc in self.rivets:
            vc.color = golden_color
        
        it = iter(self.sides)
        for vc, vc2 in zip(it, it):
            vc.color = golden_color
            vc2.color = golden_dark_color

        if self.ring is not None:
            self.ring.color = golden_dark_color

        if self.grid is not None:
            self.grid.color = golden_dark_color


class CellController:
    """Контроллер над клеткой"""
    def visual(method):
        def wrapper(self, *args, **kwargs):
            if self.lazy_view:
                return
            return method(self, *args, **kwargs)
        return wrapper
    
    def __init__(self, model: CellModel, view: CellView):
        self.model = model
        self.view = view
        self.lazy_view = False

    def is_useable(self, context: 'Context'):
        return (not({CellModifier.VOID, CellModifier.CLOSED} & self.model.modifier.prop)) and \
            (self.model.owner.is_player() if self.model.modifier.have(CellModifier.PROTECTED) else 1)
    
    def can_hit(self, context: Context, player: Player):
        return self.is_useable(context) and ((self.model.owner == player.energy) or \
            (self.model.owner == Energy.NEUTRAL) and \
            (not context.rule.HARDCORE_MODE or context.players.current().immunity))

    def can_drain(self, context: Context, player: Player):
        return self.is_useable(context) and (context.rule.NEGATIVE_HIT and ((self.model.owner == player.energy) or \
            (self.model.owner == Energy.NEUTRAL) and \
            (context.rule.DRAIN_NEUTRAL) and \
            (not context.rule.HARDCORE_MODE or context.players.current().immunity)) and \
            (((self.model.power + context.rule.DRAIN_AMOUND) >= 0) or context.rule.NEGATIVE_POWER))
    
    def can_shift(self, context: Context, player: Player, in_cell: 'Cell'):
        return self.is_useable(context) and (self.can_shift_out(context, player) and \
            in_cell.controller.can_shift_in(context, player) and \
            (self.model.index != in_cell.model.index) and \
            (in_cell in self.model.links.outgoing_links) and \
            (((self.model.power - context.rule.SHIFT_AMOUNT) >= 0) or context.rule.NEGATIVE_POWER))
    
    def can_shift_out(self, context: Context, player: Player):
        return (self.model.owner == player.energy)
            
    def can_shift_in(self, context: Context, player: Player):
        return (self.model.owner == player.energy) or \
            (self.model.owner == Energy.NEUTRAL) and context.rule.SHIFT_TO_NEUTRAL
        
    @visual
    def error_blink(self, context: Context):
        asset_manager.sounds['warn'].play()
        
        path = f'cell{self.model.index}_blink'
        prev = context.storage.get(path)
        if prev is not None:
            animation, visual = prev
            animation.done()
            visual.delete()
            context.storage[path] = None
            
        visual = asset_manager.blink_effect(*self.model.position)
        
        def blink_setter(data):
            nonlocal visual, path
            progress: float
            alpha: int
            progress, alpha = data
            
            visual.opacity = alpha
            
            if progress == 1.0:
                animation, visual = context.storage[path]
                animation.done()
                visual.delete()
                context.storage[path] = None
        
        animation = Animation(
                start_value=[0.0, 0],
                end_value=[1.0, 127],
                duration=0.5,
                setter=blink_setter,
                ease=CombinedEasing(Easing.ease_in_quad, 0.5, Easing.flip(Easing.ease_out_quad)),
            )
        context.storage[path] = [animation, visual]
        context.animator.animate(animation)
    
    @visual
    def update_content_value(self, context: Context):
        self.view.next_content.visible = True
        if self.model.modifier.have(CellModifier.VOID):
            self.view.display_sensor('X')
            return
        else:
            self.view.render_next_sensor()
        size = asset_manager.config.display_size
        original_position = self.view.original_position 
        x, y = original_position
        
        def area_setter(data):
            nonlocal original_position, size
            
            progress, x, y, nx, ny, s, ns = data
            
            self.view.content.position = x, y
            self.view.next_content.position = nx, ny
                    
            self.view.content.scale = size, s
            self.view.next_content.scale = size, ns
            
            if progress == 1.0:
                self.view.content.position = original_position
                self.view.content.scale = size, size
                self.view.next_content.visible = False
            
        context.animator.animate(
            Animation(
                start_value=[0.0, x, y+size, x, y, 0, size],
                end_value=[1.0, x, y, x, y, size, 0],
                duration=UPDATE_DELAY/2,
                setter=area_setter
            )
        )
    
    @visual
    def hover(self, context: Context, player: Player):
        if self.can_hit(context, player):
            color = (250, 250, 250)
        else:
            color = (250, 10, 10)
            
        path = f'selected_cell'
        prev = context.storage.get(path)
        if prev is not None:
            animation, visual, index = prev
            if self.model.index == index:
                visual.color = color
                return
            animation: Animation
            animation.reverse = True
           
        visual, [sx, sy, sw, sh] = asset_manager.selection_effect(*self.model.position, color=color)
        
        def selection_setter(data):
            nonlocal visual, path
            progerss, x, y, w, h = data
            
            visual.position = (x, y)
            visual.width = w
            visual.height = h

            if progerss == 0.0:
                visual.delete()
        
        animation = Animation(
                start_value=[0.0, sx-0.2, sy-0.2, sw+.4, sh+.4],
                end_value=[1.0, sx-SELECTION_THICKNESS, sy-SELECTION_THICKNESS, sw+2*SELECTION_THICKNESS, sh+2*SELECTION_THICKNESS],
                duration=0.2,
                setter=selection_setter,
                exit_value=[0],
            )
        
        context.storage[path] = [animation, visual, self.model.index]
        context.animator.animate(animation)
    
    @visual
    def electric_area(self, context: Context, energy: Energy):
        area = asset_manager.electric_area_effect(*self.model.position,
            energy.get_color())
        
        seed = randint(0, 10_000)
        jump = 0
        next_jump = 0
        prev = 0
        
        area.update(seed)
        def area_setter(data):
            nonlocal area, seed, jump, next_jump, prev
            
            progress = data
            if progress >= next_jump:
                jump += randint(0, 100)
                next_jump += random() / 2
                
            area.update(progress-prev)
            prev = progress
            if progress == 1.0:
                area.vertex_list.delete()
            
        context.animator.animate(
            Animation(
                start_value=0.0,
                end_value=1.0,
                duration=UPDATE_DELAY*0.7,
                setter=area_setter
            )
        )
    
    @visual
    def electric_missile(self, context: Context, trajectory):
        from game.Electric_effect import Sphere
        missile: Sphere = asset_manager.electric_missile_effect(*self.model.position,
            self.model.owner.get_color())
        x, y, ex, ey = trajectory
        seed = randint(0, 10_000)
        jump = 0
        next_jump = 0
        prev = 0
        
        missile.update(seed)
        def area_setter(data):
            nonlocal missile, seed, jump, next_jump, prev
            
            progress, x, y = data
            if progress >= next_jump:
                jump += randint(0, 100)
                next_jump += random() / 2
            
            radius = min(8, progress*40) 
             
            missile.update(progress-prev)
            missile.update_circle_center_only(
                x, y, radius, 16
            )
            prev = progress
            if progress == 1.0:
                missile.vertex_list.delete()
            
        context.animator.animate(
            Animation(
                start_value=[0.0, x, y],
                end_value=[1.0, ex, ey],
                duration=UPDATE_DELAY,
                setter=area_setter
            )
        )
    
    @visual
    def update_view(self):
        self.view.update()
    
    @visual
    def hit_sound(self):
        asset_manager.sounds['click'].play()
    
    def hit(self, context: Context, player: Player):
        self.charge(context, player.energy, context.rule.HIT_AMOUNT)
        self.fill(context)
        self.update_view()
        self.hit_sound()    
        return self.is_reactive(context)
    
    def drain(self, context: Context, player: Player):
        self.charge(context, player.energy, context.rule.DRAIN_AMOUND)
        self.fill(context)
        self.update_view()
        self.hit_sound()    
        return self.is_reactive(context)
        
    def shift(self, context: Context, cell: 'Cell'):
        cell.controller.charge(context, self.model.owner, context.rule.SHIFT_AMOUNT)
        cell.controller.fill(context)
        cell.controller.update_view()
        self.charge(context, self.model.owner, -context.rule.SHIFT_AMOUNT)
        self.fill(context)
        self.update_view()
        self.hit_sound()   
        return self.is_reactive(context)
    
    def charge(self, context: Context, energy: Energy, amount=1):
        self.model.input_stack.push(context, energy, amount)
        self.electric_area(context, energy)
    
    def load_energy(self, context: Context, owner: Energy, power: int):
        owner = owner if isinstance(owner, Energy) else Energy(owner) 
        if (self.model.owner != owner) or (self.model.power != power):
            self.update_content_value(context)
            self.update_view()
            self.model.owner = owner
            self.model.power = power
            self.update_view()

    def dump_energy(self, context: Context):
        return self.model.owner, self.model.power
    
    def fill(self, context: Context):
        energy, amount = self.model.input_stack.pop(context)          
        
        df1 = bool(amount)
        df2 = ((energy is not None) and (self.model.owner != energy))
        
        if (df1 or df2): # HACK
            self.update_content_value(context)
            self.update_view()
        
        self.model.power += amount
        if energy is not None:
            self.model.owner = energy

        if self.model.modifier.have(CellModifier.VOID):
            self.model.power = float('inf')
            self.model.owner = Energy.OTHER
        
        self.model.input_stack.clear()
        return self.model.owner
    
    def is_full(self, context: Context):
        lim = self.lim_power(context)
        power = abs(self.model.power)
        if self.model.modifier.have(CellModifier.FACTORY):
            return bool(power)
        return (power > lim) or (lim == power) and (not self.model.modifier.have(CellModifier.TOUGH))
    
    def lim_power(self, context: Context):
        return len(self.model.links.outgoing_links)
    
    def is_frozen(self, context: Context):
        return (self.model.owner == Energy.NEUTRAL) and context.rule.FROZEN_NEUTRAL
    
    def is_reactive(self, context: Context, gravity=True):
        if self.model.modifier.have(CellModifier.VOID):
            return False
        if not len(self.model.links.outgoing_links):
            return self.model.power
        if self.model.modifier.have(CellModifier.LOGICAL):
            return bool(self.model.power)
        return (
            self.is_full(context)   
            or (gravity and context.rule.GRAVITY_MODE and self.is_free_down())
               ) and not self.is_frozen(context)  

    def is_free_down(self):
        for l in self.model.links.outgoing_links:
            if (self.model.position[0] > l.model.position[0]) and \
                (self.model.position[1] == l.model.position[1]) and \
                l.model.owner.is_neutral():
                return True

    def reaction(self, context: Context, call_back: list):
        if not self.is_reactive(context):
            return True
        if self.is_reactive(context, gravity=False):
            self.transfer(context)
        else:
            self.gravity_transfer(context)
            
        call_back.append(lambda : self.discharge(context))
        
    def discharge(self, context: Context):
        self.update_content_value(context)
        self.model.power = 0
        self.model.owner = Energy.NEUTRAL
        self.update_view()
    
    def transfer(self, context: Context):
        if self.model.modifier.have(CellModifier.LOGICAL):
            if not self.is_full(context):
                return

        energy = self.model.owner
        for cell in self.model.links.outgoing_links:
            cell.controller.charge(context, energy, 1 if (self.model.power > 0) or context.rule.TRANSFORM_NEGATIVE_OF_REACTION else -1)

    def gravity_transfer(self, context: Context):
        energy = self.model.owner
        down_cell: Cell = None
        for cell in self.model.links.outgoing_links:
            if (self.model.position[0] > cell.model.position[0]) and \
               (self.model.position[1] == cell.model.position[1]) and \
                cell.model.owner.is_neutral():
                if down_cell is None:
                    down_cell = cell
                elif down_cell.model.position[0] < cell.model.position[0]:
                    down_cell = cell
        down_cell.controller.charge(context, energy, self.model.power)

    def transfer_animation(self, context: Context):
        if not self.is_reactive(context, gravity=True):
            return True
        if not self.is_reactive(context, gravity=False):
            return False
        
        if self.lazy_view:
            return
        
        it = iter(self.view.sides)
        for casing, arrow in zip(it, it):
            self.blink_arrow(context, arrow)
        for trajectory in self.view.missile_spawn_trajectorys:
            self.electric_missile(context, trajectory)

    @visual
    def blink_arrow(self, context: Context, arrow):
        def blink_setter(data):
            nonlocal arrow
            progress, color = data
            arrow.color = color
        
        context.animator.animate(Animation(
                start_value=[0.0, arrow.color],
                end_value=[1.0, self.model.owner.get_color()],
                duration=UPDATE_DELAY,
                setter=blink_setter,
                ease=CombinedEasing(Easing.ease_in_quad, 0.5, Easing.flip(Easing.ease_out_quad)),
            ))
    
    def delete(self):
        return 
    
class AttrProxy:
    def __init__(self, source):
        """
        target_attr_name - имя атрибута в целевом объекте, 
                          значение которого нужно проксировать
        """
        self.target_attr_name = source

    def __set_name__(self, owner, name):
        self.name = name
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        target = getattr(instance, self.target_attr_name, None)
        if target is None:
            raise AttributeError(f"No target object found in {instance}")
        return getattr(target, self.name)
    
    def __set__(self, instance, value):
        target = getattr(instance, self.target_attr_name, None)
        if target is None:
            raise AttributeError(f"No target object found in {instance}")
        setattr(target, self.name, value)

class Cell:
    model: CellModel
    view: CellView
    controller: CellController
    
    index = AttrProxy('model')
    position = AttrProxy('model')

    def __init__(self):
        self.model = CellModel()
        self.view = CellView(self.model)
        self.controller = CellController(self.model, self.view)
        
    def __repr__(self):
        return f'<{self.__class__.__name__} index="{self.index}" pos="{self.position}" owner="{self.model.owner}" power="{self.model.power}" input_energy="{self.model.input_stack}" links="{self.model.links}" />'
    
    def get(self, asm): # HACK
        return self

    def __hash__(self):
        return hash(self.model.index)
    
    def __eq__(self, value: 'Cell'):
        return self.model.index == value.model.index
    
    def delete(self):
        self.model.delete()
        self.view.delete()
        self.controller.delete()