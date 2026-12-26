from pyglet.math import Vec2, Mat4, clamp, Vec3
from typing import Tuple
from pyglet.window import Window
from operator import add
from dataclasses import dataclass
from typing import Optional

@dataclass
class CameraConfigs:
    """Конфигурация параметров камеры."""
    POSITION_ACCURACY: float = 3          # Точность округления позиции
    PROJECTION_ACCURACY: float = 3        # Точность матрицы проекции
    ZOOM_ACCURACY: float = 6              # Точность зума
    ZOOM_MIN: float = 1 / 1               # Минимальный зум
    ZOOM_MAX: float = 4 * 1               # Максимальный зум


class Camera:
    """Камера для управления 2D видом."""
    _window: Window
    position: Tuple[float, float]
    zoom: float
    configs: CameraConfigs
    origin_projection: Mat4
    current_projection: Mat4

    def __init__(self, window: Window, position: Tuple[float, float] = (0, 0), zoom: float = 1, configs: Optional[CameraConfigs] = None):
        """
        Инициализация камеры.
        
        Args:
            window: Окно Pyglet
            position: Начальная позиция камеры
            zoom: Начальный уровень масштаба
            configs: Конфигурация камеры
        """
        self._window = window
        self.position = position
        self.zoom = zoom
        self.configs = configs or CameraConfigs()
        self.round_position()
        self.update_projection()
        
    
    def begin(self):
        """Активирует камеру, устанавливая её проекцию."""
        self.origin_projection = self._window.projection
        self._window.projection = self.current_projection
    
    def end(self):
        """Деактивирует камеру, восстанавливая исходную проекцию."""
        self._window.projection = self.origin_projection

    def update_projection(self):
        """Обновляет матрицу проекции камеры."""
        x, y = self.position
        half_scaled_width, half_scaled_height = self.get_half_size()

        left = x - half_scaled_width
        right = x + half_scaled_width
        bottom = y - half_scaled_height
        top = y + half_scaled_height

        self.current_projection = Mat4.orthogonal_projection(
            left = round(left, self.configs.PROJECTION_ACCURACY),
            right = round(right, self.configs.PROJECTION_ACCURACY),
            bottom = round(bottom, self.configs.PROJECTION_ACCURACY),
            top = round(top, self.configs.PROJECTION_ACCURACY),
            z_near = -1024,
            z_far = 1024
        )

    def get_half_size(self):
        """Возвращает половину видимой области с учётом зума."""
        width, height = self._window.size
        return (width / self.zoom / 2,
                height / self.zoom / 2)
    
    def round_position(self):
        """Округляет позицию камеры согласно конфигурации."""
        x, y = self.position
        self.position = round(x, self.configs.POSITION_ACCURACY), round(y, self.configs.POSITION_ACCURACY)

    def fix_zoom(self):
        """Ограничивает зум в заданных пределах и округляет."""
        self.zoom = clamp(round(self.zoom, self.configs.ZOOM_ACCURACY), self.configs.ZOOM_MIN, self.configs.ZOOM_MAX)

    def move(self, dx: float, dy: float, zoom_factor: bool = True):
        """
        Перемещает камеру.
        
        Args:
            dx: Смещение по X
            dy: Смещение по Y
            zoom_factor: Учитывать ли текущий зум при перемещении
        """
        x, y = self.position
        if zoom_factor:
            dx, dy = dx / self.zoom, dy / self.zoom
        self.position = x + dx, y + dy
        self.round_position()
        self.update_projection()

    def zoom_to(self, zoom: float, focus_x: float = 0, focus_y: float = 0):
        """
        Изменяет масштаб камеры.
        
        Args:
            zoom: Новый масштаб
            focus_x: X точки фокуса масштабирования
            focus_y: Y точки фокуса масштабирования
        """
        if focus_x or focus_y:
            world_x, world_y = self.screen_to_world(focus_x, focus_y)
            self.zoom = zoom
            self.fix_zoom()
            new_world_x, new_world_y = self.screen_to_world(focus_x, focus_y)
            self.move((world_x - new_world_x) * self.zoom, (world_y - new_world_y) * self.zoom)
        else:
            self.zoom = zoom
            self.fix_zoom()
            self.update_projection()
    
    def focus(self, x: float, y: float):
        """
        Перемещает камеру к указанной точке.
        
        Args:
            x: Координата X
            y: Координата Y
        """
        self.position = x, y
        self.round_position()
        self.update_projection()

    def screen_to_world(self, screen_x: float, screen_y: float):
        """
        Преобразует экранные координаты в мировые.
        
        Args:
            screen_x: X экранной координаты
            screen_y: Y экранной координаты
        
        Returns:
            Координаты в мировом пространстве
        """
        x, y = self.position
        half_scaled_width, half_scaled_height = self.get_half_size()
        return (x - half_scaled_width + screen_x / self.zoom,
                y - half_scaled_height + screen_y / self.zoom)

    def world_to_screen(self, world_x: float, world_y: float):
        """
        Преобразует мировые координаты в экранные.
        
        Args:
            world_x: X мировой координаты
            world_y: Y мировой координаты
        
        Returns:
            Координаты на экране
        """
        x, y = self.position
        half_scaled_width, half_scaled_height = self.get_half_size()
        return (
            (world_x - (x - half_scaled_width)) * self.zoom,
            (world_y - (y - half_scaled_height)) * self.zoom
        )

    def __enter__(self):
        """Вход в контекст камеры."""
        self.begin()
        return self

    def __exit__(self, exception_type, exception_value, traceback):
        """Выход из контекста камеры."""
        self.end()


from pyglet.window.mouse import MIDDLE, LEFT, RIGHT

class ControllableCamera(Camera):
    """Управляемая камера с обработкой событий мыши."""
    
    def __init__(self, window, position = (0, 0), zoom = 1, configs: Optional[CameraConfigs] = None, move_key = MIDDLE | LEFT | RIGHT, factor = 1.1):
        """
        Инициализация управляемой камеры.
        
        Args:
            window: Окно Pyglet
            position: Начальная позиция
            zoom: Начальный зум
            configs: Конфигурация камеры
            move_key: Кнопки мыши для перемещения
            factor: Множитель масштабирования
        """
        super().__init__(window, position, zoom, configs)
        self.move_key = move_key
        self.factor = factor
        self.lvl = 0

    def on_resize(self, width, height):
        """Обработчик изменения размера окна."""
        self.update_projection()
    
    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        """Обработчик перетаскивания мыши."""
        if buttons & self.move_key:
            self.move(-dx, -dy)
    
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        """Обработчик прокрутки колеса мыши."""
        if scroll_y < 0:
            self.lvl += -1
            new_zoom = round(self.factor**self.lvl, 3)
            self.zoom_to(new_zoom, x, y)
            if self.configs.ZOOM_MIN > new_zoom:
                self.lvl += 1
        elif scroll_y > 0:
            self.lvl += 1
            new_zoom = round(self.factor**self.lvl, 3)
            self.zoom_to(new_zoom, x, y)
            if self.configs.ZOOM_MAX < new_zoom:
                self.lvl += -1

class LeftBottomCamera(Camera):
    def update_projection(self):
        """Обновляет матрицу проекции камеры."""
        x, y = self.position
        width, height = self._window.size

        left = x
        right = x + width
        bottom = y
        top = y + height

        self.current_projection = Mat4.orthogonal_projection(
            left = round(left, self.configs.PROJECTION_ACCURACY),
            right = round(right, self.configs.PROJECTION_ACCURACY),
            bottom = round(bottom, self.configs.PROJECTION_ACCURACY),
            top = round(top, self.configs.PROJECTION_ACCURACY),
            z_near = -8192,
            z_far = 8192
        )
        
class SubCamera(Camera):
    def get_transform_matrix(self, projection: Mat4):
        t = Vec2(projection[3][0], projection[3][1]) * self._window.size
        s = Vec2(projection[0][0], projection[1][1]) * self._window.size
        return Mat4.from_translation(Vec3(*(Vec2(*self.position)/Vec2(*self._window.size)*2), 0))
    
    def begin(self):
        self.origin_projection = self._window.projection
        self._window.projection = self.get_transform_matrix() @ self._window.projection 