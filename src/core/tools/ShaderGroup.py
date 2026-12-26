from pyglet.graphics import Group
from pyglet import gl
from core.Camera import Camera

class GroupWithID(Group):
    ID = 0

    @classmethod
    def _get_id(cls):
        cls.ID += 1
        return cls.ID

class MaskingGroup(Group):
    """То что скрывает отрисованное"""
    def __init__(self, order = 0, parent = None):
        super().__init__(order, parent)

    def set_state(self):
        
        # Включаем тест трафарета
        gl.glEnable(gl.GL_STENCIL_TEST)
        gl.glClear(gl.GL_STENCIL_BUFFER_BIT)
        # --- ШАГ 1: Рисуем маску (круг) в буфер трафарета ---
        gl.glStencilFunc(gl.GL_ALWAYS, 1, 0xFF)  # Всегда проходить тест трафарета, устанавливать значение 1
        gl.glStencilOp(gl.GL_KEEP, gl.GL_KEEP, gl.GL_REPLACE)  # Заменять значение буфера трафарета на 1 там, где рисуется круг
        # Отключаем запись в цветовой буфер, пока рисуем маску
        gl.glColorMask(gl.GL_FALSE, gl.GL_FALSE, gl.GL_FALSE, gl.GL_FALSE)
        gl.glDepthMask(gl.GL_FALSE)  # Также отключаем запись в буфер глубины
        
    
class MaskedGroup(Group):
    """Отрисованное, скрытое маской"""
    def __init__(self, order = 0, parent = None):
        super().__init__(order, parent)

    def set_state(self):
        
        # Включаем обратно запись в цветовой буфер
        gl.glColorMask(gl.GL_TRUE, gl.GL_TRUE, gl.GL_TRUE, gl.GL_TRUE)
        gl.glDepthMask(gl.GL_TRUE)
        # --- ШАГ 2: Рисуем градиент (прямоугольник) с учетом трафарета ---
        # Рисуем только там, где значение в буфере трафарета НЕ равно 1 (т.е. везде, кроме круга)
        gl.glStencilFunc(gl.GL_NOTEQUAL, 1, 0xFF)  # Рисовать там, где значение НЕ равно 1
        gl.glStencilOp(gl.GL_KEEP, gl.GL_KEEP, gl.GL_KEEP)  # Не изменять буфер трафарета

        
    
    def unset_state(self):
        gl.glDisable(gl.GL_STENCIL_TEST)
        

class StencilMaskWriter(Group):
    """Группа для записи маски в буфер трафарета"""
    def __init__(self, mask_value=1, order=0, parent=None):
        super().__init__(order, parent)
        self.mask_value = mask_value
        
    def set_state(self):
        #print(1)
        # Включаем тест трафарета
        gl.glEnable(gl.GL_STENCIL_TEST)
        gl.glClear(gl.GL_STENCIL_BUFFER_BIT)
        
        # Настраиваем запись в буфер трафарета
        gl.glStencilFunc(gl.GL_ALWAYS, self.mask_value, 0xFF)
        gl.glStencilOp(gl.GL_KEEP, gl.GL_KEEP, gl.GL_REPLACE)
        
        # Отключаем запись в цветовой буфер
        gl.glColorMask(gl.GL_FALSE, gl.GL_FALSE, gl.GL_FALSE, gl.GL_FALSE)
        gl.glDepthMask(gl.GL_FALSE)
        
    def unset_state(self):
        #print(2)
        # Возвращаем запись в цветовой буфер
        gl.glColorMask(gl.GL_TRUE, gl.GL_TRUE, gl.GL_TRUE, gl.GL_TRUE)
        gl.glDepthMask(gl.GL_TRUE)
        # Не отключаем тест трафарета, так как следующая группа будет его использовать


class StencilMaskReader(Group):
    """Группа для отрисовки контента с применением маски"""
    def __init__(self, mask_value=1, compar_func=gl.GL_NOTEQUAL, order=0, parent=None):
        super().__init__(order, parent)
        self.mask_value = mask_value
        self.compar_func = compar_func
        
    def set_state(self):
        #print(3)
        # Настраиваем тест трафарета для отображения контента
        gl.glStencilFunc(self.compar_func, self.mask_value, 0xFF)
        gl.glStencilOp(gl.GL_KEEP, gl.GL_KEEP, gl.GL_KEEP)
        
    def unset_state(self):
        #print(4)
        # Отключаем тест трафарета только в конце всей цепочки
        gl.glDisable(gl.GL_STENCIL_TEST)


class ScissorGroup(GroupWithID):
    def __init__(self, parent = None, area: tuple[float, float, float, float] = None):
        super().__init__(parent=parent)
        self.area = tuple(area or [0,0,0,0])
        self.id = self._get_id()
        
    def set_state(self):
        gl.glEnable(gl.GL_SCISSOR_TEST)
        gl.glScissor(*self.area)
        
    def unset_state(self):
        gl.glDisable(gl.GL_SCISSOR_TEST)
    
    def __eq__(self, other: 'ScissorGroup') -> bool:
        return (other.__class__ is self.__class__ and
                self.parent == other.parent and
                self.area == other.area,
                self.id == other.id
                )

    def __hash__(self) -> int:
        return hash((self.parent,
                     self.id))
        
class CameraGroup(GroupWithID):
    def __init__(self, parent = None, camera: Camera = None):
        super().__init__(parent=parent)
        self.camera = camera
        self.id = self._get_id()
    
    def set_state(self):
        self.camera.begin()
        
    def unset_state(self):
        self.camera.end()
    
    def __eq__(self, other: 'ScissorGroup') -> bool:
        return (other.__class__ is self.__class__ and
                self.parent == other.parent and
                self.id == other.id
                )

    def __hash__(self) -> int:
        return hash((self.parent,
                     self.id))
        
    