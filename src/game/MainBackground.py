from core.Rect import Rect
from pyglet.image import Texture
from pyglet.graphics import Batch, Group
from pyglet.graphics.shader import ShaderProgram, Shader
from pathlib import Path
from pyglet import gl
from pyglet.graphics import ShaderGroup

ASSETS_PATH = Path('././assets')
SHAIDER_PATH = Path('graphics/shaiders')
SHAIDER_NAME = 'defaultbg'

def _create_shader_program(path: str):
    vertex_source = _read_file(path + '.vert')
    fragment_source = _read_file(path + '.frag')
    
    vert_shader = Shader(vertex_source, 'vertex')
    frag_shader = Shader(fragment_source, 'fragment')
    program = ShaderProgram(vert_shader, frag_shader)
    
    return program
        
def _read_file(path: str):
    with open(path, 'r', encoding='utf-8') as file:
        return file.read()

class MainBackground:
    texture: Texture
    shader_program: ShaderProgram
    group: Group
    
    def __init__(self, texture: Texture, batch: Batch):
        self.batch = batch
        
        gl.glBindTexture(texture.target, texture.id)
        gl.glTexParameteri(texture.target, gl.GL_TEXTURE_MIN_FILTER, gl.GL_NEAREST)
        gl.glTexParameteri(texture.target, gl.GL_TEXTURE_MAG_FILTER, gl.GL_NEAREST)
        
        self.texture = texture
        self.shader_program = self._create_shader_program(str(ASSETS_PATH / SHAIDER_PATH / SHAIDER_NAME))
        self.group = self._create_render_group()
        self.vertex_list = self._create_background_geometry()
    
    def _create_shader_program(self, path: str):
        vertex_source = self._read_file(path + '.vert')
        fragment_source = self._read_file(path + '.frag')
        
        vert_shader = Shader(vertex_source, 'vertex')
        frag_shader = Shader(fragment_source, 'fragment')
        program = ShaderProgram(vert_shader, frag_shader)
        
        return program
        
    def _read_file(self, path: str):
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()
    
    def _create_render_group(self):
        class MainBackgroundGroup(Group):
            def __init__(self, texture, program, parent=None):
                super().__init__(parent=parent)
                self.texture = texture
                self.program = program

            def set_state(self):
                self.program.use()
                gl.glActiveTexture(gl.GL_TEXTURE0)
                gl.glBindTexture(self.texture.target, self.texture.id)
                self.program['our_texture'] = 0
                
            def unset_state(self):
                pass

            def __eq__(self, other):
                return (self.__class__ is other.__class__ and
                        self.texture.id == other.texture.id and
                        self.parent == other.parent)

            def __hash__(self):
                return hash((self.texture.id, self.parent))

        return MainBackgroundGroup(self.texture, self.shader_program)
        
    def _create_background_geometry(self):
        positions = [
            -1.0, -1.0,  # нижний левый
             1.0, -1.0,  # нижний правый
             1.0,  1.0,  # верхний правый
            -1.0,  1.0,  # верхний левый
        ]
        
        tex_coords = [
            0.0, 0.0,  # нижний левый
            1.0, 0.0,  # нижний правый
            1.0, 1.0,  # верхний правый
            0.0, 1.0,  # верхний левый
        ]
        
        indices = [0, 1, 2, 0, 2, 3]
        
        return self.shader_program.vertex_list_indexed(
            4, gl.GL_TRIANGLES, indices, batch=self.batch, group=self.group,
            position=('f', positions),
            tex_coords=('f', tex_coords)
        )
    
    def _update_uniforms(self, width: float, height: float):
        """Обновляет uniform переменные"""
        self.shader_program['window_size'] = [width, height]
        self.shader_program['texture_size'] = [self.texture.width, self.texture.height]
        
    
    def on_resize(self, width, height):
        """Вызывается при изменении размера окна"""
        self._update_uniforms(width, height)

SHAIDER_NAME2 = 'tilegrid'

class TileGrid():
    def __init__(self, tile_size, chunk_size, batch: Batch):
        self.batch = batch
        self.tile_size = tile_size
        
        self.shader_program = self._create_shader_program(str(ASSETS_PATH / SHAIDER_PATH / SHAIDER_NAME2))
        self.shader_program['tile_chunk_size'] = [tile_size, chunk_size]
        self.group = self._create_render_group()
        self.vertex_list = self._create_background_geometry()
    
    def _create_shader_program(self, path: str):
        vertex_source = self._read_file(path + '.vert')
        fragment_source = self._read_file(path + '.frag')
        
        vert_shader = Shader(vertex_source, 'vertex')
        frag_shader = Shader(fragment_source, 'fragment')
        program = ShaderProgram(vert_shader, frag_shader)
        
        return program
        
    def _read_file(self, path: str):
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()
    
    
    def _create_render_group(self):
        class TileGridGroup(Group):
            def __init__(self, program, parent=None):
                super().__init__(parent=parent)
                self.program = program

            def set_state(self):
                self.program.use()
                
            def unset_state(self):
                pass

            def __eq__(self, other):
                return (self.__class__ is other.__class__ and
                        self.parent == other.parent)

            def __hash__(self):
                return hash((self.parent))

        return TileGridGroup(self.shader_program)
    
    def _create_background_geometry(self):
        positions = [
            -1.0, -1.0,  # нижний левый
             1.0, -1.0,  # нижний правый
             1.0,  1.0,  # верхний правый
            -1.0,  1.0,  # верхний левый
        ]
        
        indices = [0, 1, 2, 0, 2, 3]
        
        return self.shader_program.vertex_list_indexed(
            4, gl.GL_TRIANGLES, indices, batch=self.batch, group=self.group,
            position=('f', positions),
        )
    
    def _update_uniforms(self, width: float, height: float):
        """Обновляет uniform переменные"""
        self.shader_program['window_size'] = [width, height]
    
    def on_resize(self, width, height):
        """Вызывается при изменении размера окна"""
        self._update_uniforms(width, height)

class FogEffect():
    def __init__(self, begin_color, end_color, batch: Batch=None, group: Group=None):
        self.begin_color = begin_color
        self.end_color = end_color
        self.batch = batch or Batch
        self.group = self.get_group(group)
        self.vertex_list = self._create_vertex_list()
        
    def get_program(self):
        self.shader_program = _create_shader_program(str(ASSETS_PATH / SHAIDER_PATH / 'fog'))
        return self.shader_program
        
    def get_group(self, parent=None):
        return ShaderGroup(
            self.get_program(), parent=parent
        )
    
    def _create_vertex_list(self):
        positions = [
            -1.0, -1.0,  # нижний левый
            1.0, -1.0,  # нижний правый
            1.0,  1.0,  # верхний правый
            -1.0,  1.0,  # верхний левый
        ]
        
        indices = [0, 1, 2, 0, 2, 3]
        
        return self.shader_program.vertex_list_indexed(
            4, gl.GL_TRIANGLES, indices, batch=self.batch, group=self.group,
            position=('f', positions),
            color1=('Bn', self.begin_color*4),
            color2=('Bn', self.end_color*4),
        )