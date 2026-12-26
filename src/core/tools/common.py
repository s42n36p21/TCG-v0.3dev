from pyglet.graphics import (
    Batch,
    Group,
    ShaderGroup,
    TextureGroup,
    )
from pyglet.shapes import (
    Rectangle,
    Circle,
    Line,
)
from pyglet.sprite import (
    Sprite,
    SpriteGroup
)
from pyglet import resource
from pyglet.math import (
    Vec2,
    Mat4,
    clamp
)
from pyglet.event import EventDispatcher
from pyglet.text import (
    Label,
    HTMLLabel,
)
from pyglet.text.caret import Caret
from pyglet.text.layout import (
    TextLayout,
    ScrollableTextLayout,
)
from pyglet.text.document import (
    AbstractDocument,
    FormattedDocument,
    UnformattedDocument
)
_print = print
def trc(file):
    def print(*args, **kwargs):
        nonlocal file
        _print(f'{file}',*args, **kwargs)
    return print