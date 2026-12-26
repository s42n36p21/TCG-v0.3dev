from pyglet.graphics import Batch
from pyglet.shapes import Rectangle
from pyglet.window import Window
import pyglet

window = Window()

class Entity:
    def __init__(self, position, color, batch):
        x, y = position
        self.view = Rectangle(x, y, 100, 100, color=color, batch=batch)

batch = Batch()

entitys = [
    Entity([100, 200], [250, 10, 10], batch),
    Entity([150, 200], [250, 250, 10], batch),
    Entity([400, 200], [250, 250, 10], batch),
    Entity([300, 300], [10, 250, 250], batch),
    Entity([100, 100], [10, 10, 250], batch),
    Entity([500, 500], [250, 10, 250], batch),
]


def swap_vertex_lists(vlist1, vlist2):
    """Swap all attributes between two vertex lists."""
    # Получаем все имена атрибутов из домена
    attribute_names = vlist1.domain.attribute_names.keys()
    
    # Сохраняем значения всех атрибутов первого списка
    temp_attrs = {}
    for attr_name in attribute_names:
        temp_attrs[attr_name] = getattr(vlist1, attr_name)[:]
    
    # Копируем атрибуты из второго в первый
    for attr_name in attribute_names:
        getattr(vlist1, attr_name)[:] = getattr(vlist2, attr_name)[:]
    
    # Копируем сохраненные атрибуты во второй
    for attr_name in attribute_names:
        getattr(vlist2, attr_name)[:] = temp_attrs[attr_name]

def swap_view(entity: Entity, other: Entity):
    swap_vertex_lists(entity.view._vertex_list, other.view._vertex_list)
    entity.view, other.view = other.view, entity.view

swap_view(entitys[0], entitys[1])
# entitys[0].view.position = [100, 100]

# player = entitys[0]
# entitys.sort(key=lambda x: x.view.y)

@window.event
def on_draw():
    batch.draw()
    
@window.event
def on_key_press(key, mod):
    pass
    
pyglet.app.run()