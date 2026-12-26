from pyglet.graphics import Batch, Group
from pyglet.graphics.shader import ShaderProgram
from pyglet.graphics.vertexdomain import VertexList, IndexedVertexList
from pyglet.image import Texture, TextureArray, TextureArrayRegion, AbstractImage, ImageData
from core.tools.logger import core_log
from typing import NamedTuple, Any
from pyglet.math import Vec2, Vec4
from pyglet.extlibs.earcut import flatten, earcut
from pyglet import resource
from os.path import exists as file_found
from core.tools.auto_id import AutoID
from dataclasses import dataclass, field
from pyglet.gl import glBindTexture, GL_TEXTURE_2D_ARRAY, glGenerateMipmap

class BatchItem(Batch):
    order: int = 0
    visible: bool = True
    draw_manager: 'DrawManager' = None
    
    def link(self, draw_manager):
        self.draw_manager = draw_manager
    
    def unlink(self):
        self.draw_manager = None
        
    def swap(self):
        if self.draw_manager is not None:
            return self.draw_manager._get_swap_batch()
    

class DrawManager:
    """Управление пакетами для стандартной отрисовки"""
    batch_list: list[BatchItem]
    
    def __init__(self):
        self.batch_list = []

    def draw(self):
        for batch in self.batch_list:
            if batch.visible:
                batch.draw()
    
    def create(self, order=0):
        core_log.debug(f"Создан batch с порядком {order}")
        batch = BatchItem()
        batch.order = order
        self.batch_list.append(batch)
        self.resort()
        return batch
    
    def resort(self):
        self.batch_list.sort(key=lambda batch: batch.order)
    
    def delete(self, batch: BatchItem):
        try:
            self.batch_list.remove(batch)
        except ValueError as er:
            core_log.warning("была попытка удалить batch, который отсутствует в списке")

    def _get_swap_batch(self): 
        return 
 
class ResourcePool:
    """Хранилище атлосов для материалов"""
    
    texture_arrays: list[TextureArray]
    
    def __init__(self):
        self.texture_arrays = []
    
    def new_array(self, width=2048, height=2048, size=16):
        self.texture_arrays.append(TextureArray.create(width, height, max_depth=size))

        return len(self.texture_arrays) - 1
    
    def add_map(self, image: AbstractImage, array_index: int):
        array = self.texture_arrays[array_index]
        return array.add(image.get_image_data())
    
    def get_map(self, array_index: int, layer: int):
        return self.texture_arrays[array_index][layer]
        
    def get_array(self, array_index: int):
        return self.texture_arrays[array_index]
    
    @staticmethod
    def pack_maps(width: int, height: int, textures: list[AbstractImage], canals_in: list[int] = None,
                  canals_out: list[int] = None, default: list[int] = None):
        pitch = width * 4
        combined_data = bytearray()
        
        canals_in = canals_in or [None]*4
        default = default or [255]*4
        r, g, b, a = canals_out or [0, 1, 2, 3]
  
        source = [texture.get_image_data().get_bytes('RGBA', pitch) if texture is not None else None for texture in textures]
        for i in range(width * height):
            combined_data.append(default[0] if canals_in[0] is None else source[canals_in[0]][i*4+r])  # R
            combined_data.append(default[1] if canals_in[1] is None else source[canals_in[1]][i*4+g])  # G
            combined_data.append(default[2] if canals_in[2] is None else source[canals_in[2]][i*4+b])  # B
            combined_data.append(default[3] if canals_in[3] is None else source[canals_in[3]][i*4+a])  # A
        
        image_data = ImageData(width, height, 'RGBA', bytes(combined_data))
        return image_data.get_texture()
        
class ShaderProgramBuilderTemplate:
    def process(self, context: 'ShaderProgramBuilder'):
        """Выполнить что-то для построения шейдера"""

class LightingFunctions(ShaderProgramBuilderTemplate):
    def process(self, context):
        count = context.get_config('light_source_quantity', 4)
    
class ShaderProgramBuilder:
    """Построение shader программы по требыванию материла"""
    def compile(self) -> str: 
        """Скомпилировать итоговый шейдер"""   
    
    def get_config(self, attribute: str, default):
         return default
    
class VertexShaderProgramBuilder(ShaderProgramBuilder):
    pass

class FragmentShaderProgramBuilder(ShaderProgramBuilder):
    pass

class MaterialShaderProgram:
    """Шейдер для материала"""
    _cache = {}

from pyglet.gl import current_context

vertex_source = '''
#version 330 core

in vec3 aPosition;
in vec2 aTexCoords;
in vec4 aColor;
in vec3 aNormal;
in vec3 aPackIndex;

in vec2 scale;
in float rotation;
in vec3 translate;

out vec3 FragPos;
out vec2 TexCoords;
out vec4 Color;
out vec3 ViewPos;
out mat3 TBN;
out vec3 PackIndex;

mat4 m_scale = mat4(1.0);
mat4 m_rotation = mat4(1.0);
mat4 m_translate = mat4(1.0);

uniform WindowBlock
    {
        mat4 projection;
        mat4 view;
    } window;

uniform vec3 viewPosition;

void main()
{
    m_translate[3][0] = translate.x;
    m_translate[3][1] = translate.y;
    m_translate[3][2] = translate.z;
    m_rotation[0][0] =  cos(-radians(rotation));
    m_rotation[0][1] =  sin(-radians(rotation));
    m_rotation[1][0] = -sin(-radians(rotation));
    m_rotation[1][1] =  cos(-radians(rotation));
    m_scale[0][0] = scale.x;
    m_scale[1][1] = scale.y;
    m_scale[2][2] = 1.0;

    mat4 model = m_translate * m_rotation * m_scale;
    //mat3 normalMatrix = transpose(inverse(mat3(model)));
    //vec3 N = normalize(normalMatrix * aNormal);
    vec3 N = normalize(vec3(model * vec4(normalize(aNormal), 0.0)));
    vec3 T = (vec3(-N.y, N.x, 0.0));
    vec3 B = (cross(N, T));

    // vec3 worldUp = vec3(0.0, 0.0, -1.0);
    // vec3 T = normalize(cross(worldUp, N));
    // if(length(T) < 0.001)
    //     T = vec3(1.0, 0.0, 0.0);
    // vec3 B = normalize(cross(N, T));

    TBN = mat3(T, B, N);
    ViewPos = viewPosition;
    Color = aColor;
    TexCoords = aTexCoords;
    PackIndex = aPackIndex;

    FragPos = vec3(model * vec4(aPosition, 1.0));
    gl_Position = window.projection * window.view * vec4(FragPos, 1.0);
}
'''
fragment_source = '''
#version 330 core

in vec3 FragPos;
in vec2 TexCoords;
in vec4 Color;
in vec3 ViewPos;
in mat3 TBN;
in vec3 PackIndex;

out vec4 FragColor;

uniform sampler2DArray packedMaps;

uniform vec3 sunDirection = vec3(0.3, 0.3, 1.0);
uniform vec3 sunColor = vec3(0.7);

uniform vec3 lightPositions[256]; // lim source_light
uniform vec3 lightColors[256]; // lim source_light
uniform vec3 lightAttenuation[256]; // lim source_light
uniform int numLights = 0;

uniform float ambientStrength = 0.1;
uniform float SpecularStrength = 0.05;
uniform float heightScale = 10.0;
uniform float glowIntensity = 1.0;

vec3 getNormalFromMap(vec3 normalMap)
{
    vec3 tangentNormal = normalMap;
    tangentNormal = tangentNormal * 2.0 - 1.0;
    return normalize(TBN * tangentNormal);
}

vec3 BlinnPhong(vec3 lightDir, vec3 viewDir, vec3 normal, vec3 albedo, float roughness, float metalness)
{
    float diff = max(dot(normal, lightDir), 0.0);
    vec3 diffuse = diff * albedo;

    // vec3 reflectDir = normalize(lightDir + viewDir);
    vec3 reflectDir = reflect(-lightDir, normal);
    
    float shininess = mix(32.0, 128.0, 1.0 - roughness);
    // float spec = pow(max(dot(normal, reflectDir), 0.0), shininess);
    float spec = pow(max(dot(viewDir, reflectDir), 0.0), shininess);

    vec3 specularColor = mix(vec3(1.0), albedo, metalness);
    vec3 specular = spec * specularColor * SpecularStrength;
    
    return diffuse + specular;
}

void main()
{   
    vec4 color = vec4(Color.rgb*2, Color.a);

    vec4 packed0 = texture(packedMaps, vec3(TexCoords, PackIndex.x)) * color;
    vec4 packed1 = texture(packedMaps, vec3(TexCoords, PackIndex.y));
    vec4 packed2 = texture(packedMaps, vec3(TexCoords, PackIndex.z));

    vec3 albedo = packed0.rgb;
    vec3 normalMap = packed1.xyz;
    float height = packed1.w;
    float ao = packed2.r;
    float roughness = packed2.g;
    float metalness = packed2.b;
    float glow = packed2.a;

    vec3 Pos = vec3(FragPos.xy, FragPos.z + (height - 0.5) * heightScale);

    vec3 normal = getNormalFromMap(normalMap);
    vec3 viewDir = normalize(ViewPos - Pos);
    
    vec3 ambient = ambientStrength * albedo * ao;
    
    vec3 result = ambient;

    vec3 emissive = glow * glowIntensity * albedo;
    // result += emissive;

    vec3 sunLighting = BlinnPhong(normalize(sunDirection), viewDir, normal, albedo, roughness, metalness);
    result += sunLighting * sunColor;
    
    for(int i = 0; i < numLights; i++)
    {
        vec3 lightDir = normalize(lightPositions[i] - Pos);
        float distance = length(lightPositions[i] - Pos);
        float attenuation = 1.0 / (lightAttenuation[i].z + lightAttenuation[i].y * distance + lightAttenuation[i].x * distance * distance);
        
        vec3 lighting = BlinnPhong(lightDir, viewDir, normal, albedo, roughness, metalness);
        
        result += lighting * lightColors[i] * attenuation;
    }
    
    FragColor = vec4(mix(result, emissive, glow), packed0.a);
}
'''

DEFAULT_SHDER_PROGRAM = current_context.create_program((vertex_source, 'vertex'),
                                          (fragment_source, 'fragment'))

def get_default_universal_shader():
    return DEFAULT_SHDER_PROGRAM

class VisualComponent:
    """Компонент визуала"""
    
    def visit(self):
        """Получение атрибутов вершины"""

    def copy(self):
        """Получить копию компонента"""
        

class Material(VisualComponent):
    """Описание материала"""
    _albedo: Texture = None # 1:RGBA
    _normal: Texture = None # 2:RGB
    _height: Texture = None # 2:A
    _occlusion: Texture = None # 3:R
    _roughness: Texture = None # 3:G
    _metalness: Texture = None # 3:B
    _glow: Texture = None # 3:A
    
    _packed0: Texture = None
    _packed1: Texture = None
    _packed2: Texture = None
    
    texture_array: TextureArray = None
    _pool: ResourcePool = None
    
    _cache = {}

    def __init__(
        self,
        albedo: Texture = None, # 1:RGBA
        normal: Texture = None, # 2:RGB
        height: Texture = None, # 2:A
        occlusion: Texture = None, # 3:R
        roughness: Texture = None, # 3:G
        metalness: Texture = None, # 3:B
        glow: Texture = None, # 3:A
        
        tex_width: int = 1024,
        tex_height: int = 1024,
        
        packed0: int = None,
        packed1: int = None,
        packed2: int = None,
        
        pool: ResourcePool = None,
        array: int = 0
        ):
        self._pool = pool or self._instance_pool()
        
        if packed0 is None:
            self._packed0 = pool.add_map((albedo or self.default_albedo(tex_width, tex_height)), array).z
        else:
            self._packed0 = packed0
        
        normal_index = None if normal is None else 0
        height_index = None if height is None else 1
        
        if packed1 is None:
            self._packed1 = pool.add_map(ResourcePool.pack_maps(tex_width, tex_height,
                [normal, height],
                [normal_index, normal_index, normal_index, height_index],
                [0, 1, 2, 3], [128, 127, 255, 128]),
                array).z
        else:
            self._packed1 = packed1
        
        occlusion_index = None if occlusion is None else 0
        roughness_index = None if roughness is None else 1
        metalness_index = None if metalness is None else 2
        glow_index = None if glow is None else 3
        
        if packed2 is None:
            self._packed2 = pool.add_map(ResourcePool.pack_maps(tex_width, tex_height,
                [occlusion, roughness, metalness, glow],
                [occlusion_index, roughness_index, metalness_index, glow_index],
                [0, 1, 2, 3], [255, 127, 127, 0]),
                array).z
        else:
            self._packed2 = packed2
        
        self._array = array
        self.texture_array = pool.get_array(array)
    
    def _instance_pool(self):
        pool = ResourcePool()
        pool.new_array(1024, 1024)
        return pool
    
    @property
    def size(self):
        return self.texture_array.width
    
    @staticmethod
    def default_albedo(width: int = 2048, height: int = 2048):
        return ResourcePool.pack_maps(
            width, height, [],
            default=[127, 127, 127, 255]
        )
    
    @staticmethod
    def default_normal(width: int = 2048, height: int = 2048):
        return ResourcePool.pack_maps(
            width, height, [],
            default=[128, 127, 255, 128]
        )
    
    @staticmethod
    def default_height(width: int = 2048, height: int = 2048):
        return ResourcePool.pack_maps(
            width, height, [],
            default=[128, 128, 128, 128]
        )
    
    @staticmethod
    def default_occlusion(width: int = 2048, height: int = 2048):
        return ResourcePool.pack_maps(
            width, height, [],
            default=[255, 255, 255, 255]
        )
    
    @staticmethod
    def default_roughness(width: int = 2048, height: int = 2048, value: float = 0.5):
        bn_value = int(255 * value)
        return ResourcePool.pack_maps(
            width, height, [],
            default=[bn_value, bn_value, bn_value, 255]
        )
    
    @staticmethod
    def default_metalness(width: int = 2048, height: int = 2048, value: float = 0.5):
        bn_value = int(255 * value)
        return ResourcePool.pack_maps(
            width, height, [],
            default=[bn_value, bn_value, bn_value, 255]
        )
    
    @staticmethod
    def default_glow(width: int = 2048, height: int = 2048, value: float = 0.0):
        bn_value = int(255 * value)
        return ResourcePool.pack_maps(
            width, height, [],
            default=[bn_value, bn_value, bn_value, 255]
        )
    
    def copy(self):
        return Material(
            packed0=self._packed0,
            packed1=self._packed1,
            packed2=self._packed2,
            pool=self._pool,
            array=self._array
        )
    
    @classmethod
    def try_load_packed_material(cls, path: str, name: str, fmt:str='png'):
        optimize = [
            'pack0',
            'pack1',
            'pack2'
        ]

        maps = []
        for tm in optimize:
            file_name = f'{path}{name}_{tm}.{fmt}'
            core_log.debug(f'путь к файлу {file_name}')
            try:
                maps.append(resource.texture(file_name))
            except Exception: # HACK
                return None

        return maps

    @classmethod
    def auto_load_material(cls, path: str, name: str, fmt:str='png', tex_size=1024, pool=None, array:int=0):
        path = str(path)
        key = (path, name)
        if (key in cls._cache):
            return cls._cache.get(key)

        texture_maps = [
            'alb',
            'norm',
            'h',
            'ao',
            'roug',
            'met',
            'glow'
        ]

        maps = cls.try_load_packed_material(path, name, fmt)
        if maps is None:
            maps = []
            for tm in texture_maps:
                file_name = f'{path}{name}_{tm}.{fmt}'
                core_log.debug(f'путь к файлу {file_name}')
                try:
                    maps.append(resource.texture(file_name))
                except Exception: # HACK
                    maps.append(None)

        mat = Material(
            *maps,
            tex_height=tex_size,
            tex_width=tex_size,
            pool=pool,
            array=array
        )
        cls._cache[key] = mat
        return mat

from pyglet.shapes import Rectangle as r
from pyglet.sprite import Sprite

class Shape:
    class _Vertex(NamedTuple):
        x: float = 0
        y: float = 0
        z: float = 0
        
        def fix(self, anchor):
            return (
                self.x - anchor[0],
                self.y - anchor[1],
                self.z
            )
        
    class _Triangle(NamedTuple):
        i: int = 0
        j: int = 0
        k: int = 0

    _count_vertexs: int = 0

    def canvas_vertexs(self):
        """Набор вершин для получения фигуры"""

    def canvas_position(self, *points: tuple[float, float]) -> tuple[list[tuple[float, float]], tuple[float, float]]:
        """Перевод точек из абсолютного пространства в пространство локального холста + абсолютный размер холста"""
        min_x = min([x for x, y in points])
        max_x = max([x for x, y in points])
        min_y = min([y for x, y in points])
        max_y = max([y for x, y in points])

        width = max_x - min_x
        height = max_y - min_y

        return [
            [((x - min_x) / width, (y - min_y) / height) for x, y in points],
            [width, height]
        ]
    
    @property
    def count_vertexs(self):
        return self._count_vertexs
    
    def canvas_size(self, *points: tuple[float, float]):
        min_x = min([x for x, y in points])
        max_x = max([x for x, y in points])
        min_y = min([y for x, y in points])
        max_y = max([y for x, y in points])

        width = max_x - min_x
        height = max_y - min_y
        
        return width, height

class UnionShape(Shape):
    def __init__(self, *shapes):
        super().__init__()
        self._shapes: list['Shape'] = list(shapes)

    @property
    def count_vertexs(self):
        try:
            count_vertexs = sum([shape.count_vertexs for shape in self._shapes])
            return count_vertexs 
        except:
            return 0

    def canvas_vertexs(self):
        result = [[],[]]
        for shape in self._shapes:
            for i, e in enumerate(shape.canvas_vertexs()):
                result[i].append(e)
        return result
    
class Rect(Shape):
    _count_vertexs: int = 4

    def canvas_vertexs(self):
        return (
            [
                self._Vertex(0, 0, 0),
                self._Vertex(1, 0, 0),
                self._Vertex(1, 1, 0),
                self._Vertex(0, 1, 0)
            ],
            [self._Triangle(0, 1, 2),
             self._Triangle(0, 2, 3)]
        )

from math import pi, sin, cos, radians

class Circle(Shape):
    def __init__(self,
        radius: float = 0,
        segments: int = None
        ):
        self._count_vertexs = segments or max(14, int(radius / 1.25))

    def canvas_vertexs(self):
        tau_segs = pi * 2 / (self._count_vertexs-1)

        vertexs = [self._Vertex(0.5, 0.5)]
        vertexs.extend([
            self._Vertex(
                y=sin(i * tau_segs) / 2 + 0.5,
                x=cos(i * tau_segs) / 2 + 0.5,
                z=0
            ) 
            for i in range(self._count_vertexs-1)
        ])
        
        indexes = [
            self._Triangle(
                i=0, # center
                j=i,
                k=i+1
            )
            for i in range(1, self._count_vertexs-1)
        ]
        indexes.append(
            self._Triangle(
                i=0, # center
                j=self._count_vertexs-1,
                k=1
            )
        )

        return (
            vertexs,
            indexes
        )
from pyglet.shapes import Arc
class Ring(Shape):
    def __init__(self,
        radius: float = 0,
        segments: int = None,
        thickness: float = 0.5
        ):
        self._count_vertexs = (segments or max(14, int(radius / 1.25))) * 2
        self.thickness = thickness

    def canvas_vertexs(self):
        tau_segs = pi * 2 / (self._count_vertexs)
        t = self.thickness

        vertexs = []
        vertexs.extend([
            self._Vertex(
                y=sin(i * tau_segs) / 2 * (1-(i & 1)*t) + 0.5,
                x=cos(i * tau_segs) / 2 * (1-(i & 1)*t) + 0.5,
                z=0
            ) 
            for i in range(self._count_vertexs)
        ])
        
        indexes = [
            self._Triangle(
                i=i,
                j=i+1,
                k=i+2
            )
            for i in range(self._count_vertexs-2)
        ]
        indexes.append(
            self._Triangle(
                i=self._count_vertexs-2,
                j=self._count_vertexs-1,
                k=0
            )
        )
        indexes.append(
            self._Triangle(
                i=self._count_vertexs-1,
                j=0,
                k=1
            )
        )

        return (
            vertexs,
            indexes
        )

class Triangle(Shape):
    _count_vertexs: int = 3

    def __init__(self,
        a: tuple[float, float]=(0,0),
        b: tuple[float, float]=(0,0),
        c: tuple[float, float]=(0,0)
        ):
        self.a = a
        self.b = b
        self.c = c

    def canvas_vertexs(self):
        a, b, c = self.a, self.b, self.c

        points, size = self.canvas_position(a, b, c)
        na, nb, nc = points

        return (
            [
             self._Vertex(
                x=na[0],
                y=na[1],
                z=0),
             self._Vertex(
                x=nb[0],
                y=nb[1],
                z=0),
             self._Vertex(
                x=nc[0],
                y=nc[1],
                z=0,)
            ],
            [self._Triangle(0, 1, 2)]
        )

class Line(Shape):
    _count_vertexs: int = 4

    def __init__(self,
        a: tuple[float, float]=(0,0),
        b: tuple[float, float]=(0,0),
        thickness: float = 1,
        anchor: float = 0.5 
        ):
        self.a = a
        self.b = b
        self.thickness = thickness
        self.anchor = anchor
    

    def canvas_vertexs(self):
        left = self.anchor * self.thickness
        right = self.thickness - left

        a, b = self.a, self.b
        x1, y1 = a
        x2, y2 = b

        gap: Vec2 = Vec2(x2, y2) - Vec2(x1, y1)
        gap = gap.normalize()

        s1 = gap.rotate(pi / 2) * left + a
        s2 = gap.rotate(-pi / 2) * right + a
        e1 = gap.rotate(pi / 2) * left + b
        e2 = gap.rotate(-pi / 2) * right + b

        points, size = self.canvas_position(s2, e2, e1, s1)
        na, nb, nc, nd = points

        return (
            [
             self._Vertex(
                x=na[0],
                y=na[1],
                z=0),
             self._Vertex(
                x=nb[0],
                y=nb[1],
                z=0),
             self._Vertex(
                x=nc[0],
                y=nc[1],
                z=0),
            self._Vertex(
                x=nd[0],
                y=nd[1],
                z=0)
            ],
            [
                self._Triangle(0, 1, 2),
                self._Triangle(0, 2, 3)
            ]
        )

class Polygon(Shape):
    def __init__(self, *points):
        self.points = points
        self._count_vertexs = len(points)
    
    def canvas_vertexs(self):
        trans_x, trans_y = self.points[0]
        coords = [[x - trans_x, y - trans_y] for x, y in self.points]

        vertices = flatten([coords])["vertices"]
        indexs = earcut(vertices)
        it = iter(vertices)
        vertexs = [(x, y) for x, y in zip(it, it)]
        points, size = self.canvas_position(*vertexs)

        it_indexs = iter(indexs)
        
        return (
            [
             self._Vertex(
                x=x,
                y=y,
                z=0)
                for x, y in points
            ],
            [self._Triangle(i, j, k)
             for i, j, k in zip(it_indexs, it_indexs, it_indexs)
             ]
        )

class Geometry(VisualComponent):
    """Описание геометрии объекта"""    
    _shape: Shape = None
    _scale: tuple[float, float]
    _rotation: float
    _translate: tuple[float, float, float]
    _anchor: tuple[float, float]
    
    _canvas = None
    
    def __init__(
        self,
        shape: Shape = Rect(),
        scale: tuple[float, float] = [1, 1],
        rotation: float = 0,
        translate: tuple[float, float, float] = [0, 0, 0],
        anchor: tuple[float, float] = [0, 0],
        ):
        x, y, *z = translate

        self._shape = shape
        self._scale = tuple(scale)
        self._rotation = rotation
        self._translate = (x, y, z[0] if z else 0)
        self._anchor = tuple(anchor)
        
        self._render()
        
    def _render(self):
        self._canvas = self._shape.canvas_vertexs()
    
    @property
    def count_vertexs(self):
        return self._shape.count_vertexs
    
    def transform(self):
        count_vertexs = self._shape.count_vertexs
        x, y, z = self._translate
        ax, ay = self._anchor
        sx, sy = self._scale
        return dict(
            translate=('f', (x + ax*sx, y + ay*sy, z) * count_vertexs),
            scale=('f', (sx, sy) * count_vertexs),
            rotation=('f', (self._rotation,) * count_vertexs),
        )
    
    def position(self):
        return dict(
            aPosition=('f', tuple([coord for vertex in self._canvas[0] for coord in vertex.fix(self._anchor)]))
        )
    
    def indexs(self):
        return tuple([index for triangle in self._canvas[1] for index in triangle])
            
    def normal(self, modifier: 'ModifierVertex'):
        return dict(
            aNormal=('f', tuple(modifier._normal) * self._shape.count_vertexs)
        )
    
    def color(self, modifier: 'ModifierVertex'):
        return dict(
            aColor=('Bn', tuple(modifier._color) * self._shape.count_vertexs)
        )
        
    def material(self, material: Material):
        return dict(
            aPackIndex=('f',tuple([
            material._packed0,
            material._packed1,
            material._packed2
            ]) * self._shape.count_vertexs)
        )
    
    def matirial_uv(self, modifier: 'ModifierVertex', material: Material):
        """Позиция UV для текстурирования материала"""
        transform = modifier.uv_transform(material.size, self)
        uv = [(transform @ Vec4(*vertex, 1))[:2] for vertex in self._canvas[0]] # HACK
        return dict(
            aTexCoords=('f', tuple([coord for vertex in uv for coord in vertex]))
        )
    
    def copy(self):
        return Geometry(
            shape=self._shape,
            scale=self._scale,
            rotation=self._rotation,
            translate=self._translate,
            anchor=self._anchor
        )

class Rectangle(Geometry):
    _count_vertexs: int = 4
    
    def get_positions(self):
        return super().get_positions()

from ctypes import c_float

class Light:
    """Источник освещения"""
    position: tuple[float, float, float]
    color: tuple[float, float, float]
    attenuation: tuple[float, float, float]
    program: ShaderProgram
    index: int
    
    _lights: dict[int, list['Light']] = {}
    
    def __init__(self, position=(0,0,0), color=(255,255,255), attenuation=(0.032, 0.09, 1.0), program: ShaderProgram=None):
        self.position = position
        self.color = color
        self.attenuation = attenuation
        self.program = program
        lights: list = self._lights.get(program.id)
        if lights is None:
            self._lights[program.id] = []
            lights = self._lights.get(program.id)
        self.index = len(lights)
        lights.append(self)
        self.program['numLights'] = len(lights)
        self.update()
        
    def delete(self):
        lights = self._lights.get(self.program.id)
        lights.pop(self.index)
        
        for index, other_ligts in enumerate(lights):
            other_ligts.index = index
            self.update()
        
        self.program['numLights'] = len(lights)
        
    def normalize_color(self, color):
        r, g, b, *a = color
        return (r/255, g/255, b/255, (a[0]/255 if a else 1.0))
    
    def update(self):      
        try:
            self.program['lightPositions'][self.index] = (c_float * 3)(*self.position) #* 16
            self.program['lightColors'][self.index] = (c_float * 3)(*self.normalize_color(self.color)[:3]) #* 16
            self.program['lightAttenuation'][self.index] = (c_float * 3)(*self.attenuation) #* 16
        except Exception as er:
            print('Редкая ошибка', er) # FIXME
   
from pyglet.math import Mat4

class ModifierVertex(VisualComponent):
    """Дополнительные параметры вершины"""
    _color: tuple[int, int, int, int] = (127, 127, 127, 255) # NOTE Цвет маштабируеться в 2 раза
    _normal: tuple[float, float, float] = (0, 0, 1)
    _offset: tuple[float, float] = (0, 0)
    _tileing: tuple[float, float] = (1, 1)
    _shear: float = 0
    _mapping: True # NOTE глобальный или локальный мапинг
    
    def __init__(
        self,
        color: tuple[int, int, int, int] = (127, 127, 127, 255),
        normal: tuple[float, float, float] = (0, 0, 1),
        offset: tuple[float, float] = (0, 0),
        tileing: tuple[float, float] = (1, 1),
        shear: float = 0,
        mapping: bool = True
        ):
        r, g, b, *a = color
        self._color = (r, g, b, a[0] if a else 255)
        self._normal = tuple(normal)
        self._offset = tuple(offset)
        self._tileing = tuple(tileing)
        self._shear = shear
        self._mapping = mapping
    
    def uv_transform(self, size: int, geometry: Geometry):
        x, y = self._offset
        
        if self._mapping:
            translate: Mat4 = Mat4().translate([x/size, y/size, 0])
            rotate: Mat4 = Mat4().rotate(radians(self._shear), (0,0,1))
            scale: Mat4 = Mat4().scale([*self._tileing, 1])
        else:
            dx, dy, *_ = geometry._translate
            translate: Mat4 = Mat4().translate([(x + dx)/size , (y + dy)/size, 0])
            rotate: Mat4 = Mat4().rotate(radians(self._shear - geometry._rotation), (0,0,1))
            scale: Mat4 = Mat4().scale([*self._tileing, 1])

        transform = translate @ rotate @ scale
        return transform
    
    def copy(self):
        return ModifierVertex(
            color=self._color,
            normal=self._normal,
            offset=self._offset,
            tileing=self._tileing,
            shear=self._shear
        )

class PoolArray:
    """Массив пула объектов, которые можно взаимо-заменять"""
    
    pool: list[VertexList]
    filling_count: int
    factory: callable
    
    def __init__(self, factory):
        self.pool = list()
        self.filling_count = 0
        self.factory = factory

    def new(self):
        return self.factory()

    def allocate(self, value: int):
        self.pool.extend([self.new() for _ in range(value)])

    def create(self):
        if self.filling_count >= len(self.pool):
            self.allocate(max(8, len(self.pool) >> 1))

        self.filling_count += 1
        return self.pool[self.filling_count - 1]

    def free(self, lim: int = None):
        lim = min(lim, len(self.pool) - self.filling_count)
        for _ in range(lim):
            self.pool.pop().delete()

    def delete(self, vao):
        if vao not in self.pool:
            return
        index = self.pool.index(vao)
        self.filling_count -= 1
        self.pool[index], self.pool[self.filling_count] = self.pool[self.filling_count], self.pool[index]
        return self.pool[self.filling_count]

@dataclass(frozen=True)
class VisualTemplate:
    """Состоявляющие визуального объекта, по которым можно определить возможность преобразования его в другой"""
    count_vertexs: int
    indexs: tuple[int]
    batch: Batch
    group: Group
    program: ShaderProgram
    prototype: dict[str, Any] = field(compare=False, hash=False)

    def get_factory(self):
        hide = (0, 0, 0) * self.count_vertexs
    
        def factory():
            nonlocal self, hide
            new = self.program.vertex_list_indexed(
                self.count_vertexs, GL_TRIANGLES, self.indexs, self.batch, self.group,
                **self.prototype,
            )
            new.aPosition[:] = hide
            return new
        return factory
    

class Pool: 
    """Оптмизация, для переиспользования ещё неудаленных vao"""
    
    pool_template: dict[VisualTemplate, PoolArray]

    def __init__(self):
        self.pool_template = dict()

    def _get_tmp_pool(self, visual: 'Visual'):
        tmp = visual._get_template()

        pool = self.pool_template.get(tmp)
        if pool is None:
            self.pool_template[tmp] = pool = PoolArray(tmp.get_factory())
        
        return tmp, pool

    def create(self, visual: 'Visual'):
        """Создание vao, с задействованием пула.
        Будет переиспользование незадействоваых vao"""
        
        tmp, pool = self._get_tmp_pool(visual)

        visual._vertex_list = pool.create()
        visual._set_data(tmp.prototype)

    def delete(self, visual: 'Visual'):
        """Удаление vao, с задействованим пула. 
        Объект не будет удалём, а просто будет скрыт."""

        tmp, pool = self._get_tmp_pool(visual)

        return pool.delete(visual._vertex_list)


from pyglet.gl import (
    GL_BLEND,
    GL_ONE_MINUS_SRC_ALPHA,
    GL_SRC_ALPHA,
    GL_TEXTURE0,
    GL_TRIANGLES,
    glActiveTexture,
    glBindTexture,
    glBlendFunc,
    glDisable,
    glEnable,
)

class VisualGroup(Group):
    """Главная группа для визуального представления"""
    def __init__(self, texture_array: TextureArray, blend_src: int, blend_dest: int,
                 program: ShaderProgram, parent: Group | None = None):
        super().__init__(parent=parent)
        self.texture_array = texture_array
        self.blend_src = blend_src
        self.blend_dest = blend_dest
        self.program = program

    def set_state(self) -> None:
        self.program.use()

        glActiveTexture(GL_TEXTURE0)
        glBindTexture(self.texture_array.target, self.texture_array.id)

        glEnable(GL_BLEND)
        glBlendFunc(self.blend_src, self.blend_dest)

    def unset_state(self) -> None:
        glDisable(GL_BLEND)
        self.program.stop()
    
    def __eq__(self, other: 'VisualGroup') -> bool:
        return (other.__class__ is self.__class__ and
                self.program is other.program and
                self.parent == other.parent and
                self.texture_array.target == other.texture_array.target and
                self.texture_array.id == other.texture_array.id and
                self.blend_src == other.blend_src and
                self.blend_dest == other.blend_dest)

    def __hash__(self) -> int:
        return hash((self.program, self.parent,
                     self.texture_array.id, self.texture_array.target,
                     self.blend_src, self.blend_dest))

class VisualProperty:
    def __set_name__(self, owner, name):
        self.name = f"_{name}"
    
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return getattr(instance, self.name, None)
    
    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError(f"{self.name[1:]} must be positive")
        setattr(instance, self.name, value)
    
    def __delete__(self, instance):
        delattr(instance, self.name)

class Visual:
    """Визуальное представление объекта"""
    _batch: Batch = None
    _group: VisualGroup = None
    _pool: Pool = None
    _user_group: Group = None
    _program: ShaderProgram = None
    _vertex_list: VertexList | IndexedVertexList = None
    _visible: bool = True

    group_class = VisualGroup
    _blend_src: int = GL_SRC_ALPHA,
    _blend_dest: int = GL_ONE_MINUS_SRC_ALPHA,
    
    _material: Material = None
    _geometry: Geometry = None
    _modifier: ModifierVertex = None

    _on_update_data: dict = None
    
    def __init__(
        self,
        material: Material = None,
        geometry: Material = None,
        modifier: Material = None,
        blend_src: int = GL_SRC_ALPHA,
        blend_dest: int = GL_ONE_MINUS_SRC_ALPHA,
        batch: Batch = None,
        group: Group = None,
        pool: Pool = None,
        program: ShaderProgram = None,
        visible: bool = True
    ):  
        self._material = material or Material()
        self._geometry = geometry or Geometry()
        self._modifier = modifier or ModifierVertex()
        self._program = program or get_default_universal_shader()
        self._batch = batch
        self._blend_src = blend_src
        self._blend_dest = blend_dest
        self._user_group = group
        self._group = self.get_group()
        self._pool = pool
        self._create_vertex_list()
        self.visible = visible
        self._on_update_data = dict()
        
    def _create_vertex_list(self) -> None:
        """Создаём список вершин"""        
        
        # core_log.debug(f'Данные, переданые в вершинный список {data}')
        # core_log.debug(f'Индексы вершинного списка {self._geometry.indexs()}')

        if self._pool is None:
            self._vertex_list = self._program.vertex_list_indexed(
                self._geometry.count_vertexs, GL_TRIANGLES, self._geometry.indexs(), self._batch, self._group,
                **self._get_data()
            )
            return
        
        self._pool.create(self)

    def _get_template(self):
        return VisualTemplate(
            self._geometry.count_vertexs,
            self._geometry.indexs(),
            self._batch,
            self._group,
            self._program,
            self._get_data()
        )

    def _get_data(self):
        return {
            **self._geometry.position(),
            **self._geometry.matirial_uv(self._modifier, self._material),
            **self._geometry.color(self._modifier),
            **self._geometry.normal(self._modifier),
            **self._geometry.material(self._material),
            **self._geometry.transform()
            }

    def _set_data(self, data: dict[str, Any]):
        for attr, [fmt, value] in data.items():
            getattr(self._vertex_list, attr)[:] = value
        
    def modify(self, data: dict = None):
        """Обновление параметров, без перестройки вершин"""
    
    def update(self, data: dict = None):
        """Обновдение параметров"""
        self.modify(data)
        
        if data.get('rot'):
            self._vertex_list.rotation[:] = (data['rot'],)* self._geometry.count_vertexs
        if data.get('scale'):
            self._vertex_list.scale[:] = data['scale']* self._geometry.count_vertexs
        if data.get('trans'):
            x, y = data['trans']
            self._vertex_list.translate[:] = (x,y) * self._geometry.count_vertexs
    
    def show(self):
        """Показать, если не видно"""
        self._vertex_list.aPosition[:] = self._geometry.position().get('aPosition')[1]
        self._visible = True

    def hide(self):
        """Скрыть элемент"""
        self._vertex_list.aPosition[:] = (0, 0, 0) * self._geometry.count_vertexs
        self._visible = False

    def __del__(self) -> None:
        try:
            self.delete()
        except Exception:  # noqa: BLE001, S110
            pass

    def delete(self):
        if self._vertex_list is None:
            return
        
        if self._pool is None:
            self._vertex_list.delete()
        else:
            self.visible = False
            self._pool.delete(self)
            
        self._vertex_list = None
        self._group = None
        
    def get_group(self) -> VisualGroup:
        return self.group_class(self._material.texture_array, self._blend_src, self._blend_dest, self._program, self._user_group)

    def draw(self):
        self._group.set_state_recursive()
        self._vertex_list.draw(GL_TRIANGLES)
        self._group.unset_state_recursive()

    @property
    def visible(self):
        return self._visible
    
    @visible.setter
    def visible(self, value):
        if self._visible == value:
            return
        if value:
            self.show()
        else:
            self.hide()

    @property
    def position(self):
        return self._geometry._translate
    
    @position.setter
    def position(self, value):
        x, y, *z = value

        self._geometry._translate = (x, y, z[0] if z else self._geometry._translate[2])
        self._set_data(self._geometry.transform())

    @property
    def rotation(self):
        return self._geometry._rotation
    
    @rotation.setter
    def rotation(self, value):
        self._geometry._rotation = value
        self._set_data(self._geometry.transform())

    @property
    def scale(self):
        return self._geometry._scale
    
    @scale.setter
    def scale(self, value):
        self._geometry._scale = value
        self._set_data(self._geometry.transform())

    @property
    def offset(self):
        return self._modifier._offset
    
    @offset.setter
    def offset(self, value):
        self._modifier._offset = value
        self._set_data(self._geometry.matirial_uv(self._modifier, self._material))

    @property
    def tileing(self):
        return self._modifier._tileing
    
    @tileing.setter
    def tileing(self, value):
        self._modifier._tileing = value
        self._set_data(self._geometry.matirial_uv(self._modifier, self._material))


    @property
    def color(self):
        return self._modifier._color
    
    @color.setter
    def color(self, value):
        r, g, b, *a = value
        self._modifier._color = (r, g, b, a[0] if a else 255)
        self._set_data(self._geometry.color(self._modifier))


class UnionVisual:
    """Объединение нескольких визуальных элементов, для единого редактирования"""


class VisualEditor:
    """Мастер редактирование визуального представления"""

