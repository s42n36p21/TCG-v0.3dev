from math import cos, sin
from pathlib import Path

from pyglet.graphics import ShaderGroup, Batch, Group
from pyglet.graphics.shader import Shader, ShaderProgram
from pyglet import gl

def _read_file(path: str):
    with open(path, 'r', encoding='utf-8') as file:
        return file.read()
    
def _create_shader_program(path: str):
    vertex_source = _read_file(path + '.vert')
    fragment_source = _read_file(path + '.frag')
    
    vert_shader = Shader(vertex_source, 'vertex')
    frag_shader = Shader(fragment_source, 'fragment')
    program = ShaderProgram(vert_shader, frag_shader)
    
    return program


ASSETS_PATH = Path('././assets')
SHAIDER_PATH = Path('graphics/shaiders')
SHAIDER_NAME = 'electric'
PROGRAM = _create_shader_program(str(ASSETS_PATH / SHAIDER_PATH / SHAIDER_NAME))

class AreaGroup(Group):
    def __init__(self, blend_src: int, blend_dest: int, program: ShaderProgram, parent: Group | None = None) -> None:
        super().__init__(parent=parent)
        self.program = program
        self.blend_src = blend_src
        self.blend_dest = blend_dest

    def set_state(self) -> None:
        self.program.bind()
        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(self.blend_src, self.blend_dest)

    def unset_state(self) -> None:
        gl.glDisable(gl.GL_BLEND)
        self.program.unbind()

    def __eq__(self, other) -> None:
        return (other.__class__ is self.__class__ and
                self.program == other.program and
                self.parent == other.parent and
                self.blend_src == other.blend_src and
                self.blend_dest == other.blend_dest)

    def __hash__(self) -> int:
        return hash((self.program, self.parent, self.blend_src, self.blend_dest))
        
class Area:
    def __init__(self, x, y, width, height, color, batch=None, group=None):
        self.frame = 0
        self.count_vert = 4
        self.batch = batch or Batch()
        self.shader_program: ShaderProgram = PROGRAM
        self.group: ShaderGroup = AreaGroup(gl.GL_SRC_ALPHA,
                    gl.GL_ONE_MINUS_SRC_ALPHA, program=self.shader_program, parent=group)
        
        r,g,b,*a = color
        color = [r, g, b, a[0] if a else 255]
        
        self.vertex_list = self._create_vertex_list(x, y, width, height, color)
        
        self.shader_program['iTime'] = 0.0 
        self.shader_program['scale'] = 1e-1
        
        
    def _create_vertex_list(self, x, y, w, h, color):
        positions = [
            x, y,  # нижний левый
            x+w, y,  # нижний правый
            x+w, y+h,  # верхний правый
            x, y+h,  # верхний левый
        ]
        
        indices = [0, 1, 2, 0, 2, 3]
        
        uv_coords = [
            0.0, 0.0,  # нижний левый
            1.0, 0.0,  # нижний правый
            1.0, 1.0,  # верхний правый
            0.0, 1.0,  # верхний левый
        ]
        
        return self.shader_program.vertex_list_indexed(
            4, gl.GL_TRIANGLES, indices, batch=self.batch, group=self.group,
            position=('f', positions),
            color=('Bn', color * 4),
            uv_coord = ('f', uv_coords),
            frame=('f',(self.frame,)*4)
        )
    def draw(self):
        self.batch.draw()
    
    def update(self, dt):
        self.frame += dt
        self.vertex_list.frame[:] = (self.frame,) * self.count_vert
        self.shader_program['scale'] *= 1.0
        
class Sphere(Area):
    
    def __init__(self, x, y, radius, segments, color, batch=None, group=None):
        super().__init__(x,y,radius, segments,color,batch, group)
    
    def _create_vertex_list(self, x, y, radius, segments, color):
        # Генерируем вершины для круга (центр + точки окружности)
        
        self.shader_program['scale'] = 1e-8
        positions = [x, y]  # центр круга
        
        # Угол между сегментами
        angle_step = 2 * 3.1415926535 / segments
        
        # Добавляем точки на окружности
        for i in range(segments + 1):
            angle = i * angle_step
            px = x + radius * cos(angle)
            py = y + radius * sin(angle)
            positions.extend([px, py])
        
        # Генерируем индексы для треугольников (центр + две соседние точки на окружности)
        indices = []
        for i in range(1, segments + 1):
            indices.extend([0, i, i + 1])
        
        # UV координаты (для центра и точек на окружности)
        uv_coords = [0.5, 0.5]  # центр
        
        for i in range(segments + 1):
            angle = i * angle_step
            u = 0.5 + 0.5 * cos(angle)
            v = 0.5 + 0.5 * sin(angle)
            uv_coords.extend([u/6, v/6])
        self.count_vert = segments + 2
        return self.shader_program.vertex_list_indexed(
            segments + 2, gl.GL_TRIANGLES, indices, batch=self.batch, group=self.group,
            position=('f', positions),
            color=('Bn', color * (segments + 2)),  # один цвет на все вершины
            uv_coord=('f', uv_coords),
            frame=('f', (self.frame,)*(segments + 2))
        )
    
    def update_circle_center_only(self, x, y, radius, segments):
        """
        Быстрое обновление только центра круга (без изменения радиуса)
        """
        vertex_list = self.vertex_list
        positions = [x, y]  # центр круга
        
        # Угол между сегментами
        angle_step = 2 * 3.1415926535 / segments
        
        # Добавляем точки на окружности
        for i in range(segments + 1):
            angle = i * angle_step
            px = x + radius * cos(angle)
            py = y + radius * sin(angle)
            positions.extend([px, py])
        
        vertex_list.position[:] = positions
        
    
    