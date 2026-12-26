from dataclasses import dataclass
from pyglet.math import Vec2
from .Rect import Rect
from pyglet import gl
from pyglet.image import Texture
from pyglet.sprite import get_default_shader, SpriteGroup
from enum import Enum, auto
from pyglet.text import Label  
from pyglet.graphics import Batch


def set_pixel_art_texture(texture: Texture):
    """Отключить интерполяцию у текстуры для пиксельной графики"""
    gl.glBindTexture(texture.target, texture.id)
    gl.glTexParameteri(texture.target, gl.GL_TEXTURE_MIN_FILTER, gl.GL_NEAREST)
    gl.glTexParameteri(texture.target, gl.GL_TEXTURE_MAG_FILTER, gl.GL_NEAREST)
    
    return texture

class DepthSpriteGroup(SpriteGroup):
    def set_state(self):
        self.program.use()

        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(self.texture.target, self.texture.id)

        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(self.blend_src, self.blend_dest)

        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glDepthFunc(gl.GL_LESS)

    def unset_state(self):
        gl.glDisable(gl.GL_BLEND)
        gl.glDisable(gl.GL_DEPTH_TEST)

        self.program.stop()

class Direction(Enum):
    """Направления взгляда"""
    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()

class Moving(Enum):
    """Перемещение"""
    STOP = auto()
    WALKING = auto()
    RUNNING = auto()

class Interaction(Enum):
    """Взаимодейтвие"""
    FREE = auto()
    USE = auto()

class ActorAction:
    """Действие персонажа"""
    def __init__(self, actor: 'Actor'):
        self.actor = actor
        self.direction: Direction = Direction.DOWN
        self.moving: Moving = Moving.STOP
        self.interaction = Interaction.FREE

    def look_at(self, x, y):
        """Посмотреть на точку x, y"""
    
    def step(self):
        """Сделать шаг"""

    def use(self):
        """Взаимодействие"""

class ActorSpriteManager:
    pass


class ActorTitle:
    """Значение над персонажем"""
    def __init__(self, name: str, dy: float, color: tuple[float, float, float], batch: Batch):
        self._lable = Label(
            text=name,
            height=dy,
            anchor_x='center',
            color=color, batch=batch
        )
        self._lable.opacity = 100

    @property
    def name(self):
        return self._lable.text
    
    @name.setter
    def name(self, new):
        self._lable.text = new

    @property
    def color(self):
        return self._lable.text
    
    @color.setter
    def color(self, new):
        self._lable.color = new
        self._lable.opacity = 100
    
    @property
    def position(self):
        return self._lable.text
    
    @position.setter
    def position(self, new):
        self._lable.position = new

@dataclass
class ActorPhysicModel:
    position: Vec2
    colider: Rect
    speed: float

class Actor:
    """Персонаж"""
    title: ActorTitle
    sprite: ActorSpriteManager
    physic: ActorPhysicModel
    action: ActorAction

    def __init__(self):
        pass

    def update(self, dt):
        pass


def create_npc():
    return 

