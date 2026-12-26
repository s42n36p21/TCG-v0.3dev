from pyglet.window import Window
from pyglet.window.key import KeyStateHandler

class a(Window):
    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        return super().on_mouse_drag(x, y, dx, dy, buttons, modifiers)

    def on_mouse_enter(self, x, y):
        return super().on_mouse_enter(x, y)
    
    def on_mouse_leave(self, x, y):
        return super().on_mouse_leave(x, y)
    
    def on_mouse_motion(self, x, y, dx, dy):
        return super().on_mouse_motion(x, y, dx, dy)
    
    def on_mouse_press(self, x, y, button, modifiers):
        return super().on_mouse_press(x, y, button, modifiers)
    
    def on_mouse_release(self, x, y, button, modifiers):
        return super().on_mouse_release(x, y, button, modifiers)
    
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        return super().on_mouse_scroll(x, y, scroll_x, scroll_y)
    
    def on_activate(self):
        return super().on_activate()
    
    def on_close(self):
        return super().on_close()
    
    def on_hide(self):
        return super().on_hide()
    
    def on_show(self):
        return super().on_show()
    
    def on_resize(self, width, height):
        return super().on_resize(width, height)
    
    def on_text_motion_select(self, motion):
        return super().on_text_motion_select(motion)
    
    def on_text(self, text):
        return super().on_text(text)
    
    def on_text_motion(self, motion):
        return super().on_text_motion(motion)
    
    def on_deactivate(self):
        return super().on_deactivate()
    
    def on_draw(self):
        return super().on_draw()
    
    def on_key_press(self, symbol, modifiers):
        return super().on_key_press(symbol, modifiers)
    
    def on_key_release(self, symbol, modifiers):
        return super().on_key_release(symbol, modifiers)

class MouseEvents:
    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        """Рысканье курсора"""

    def on_mouse_enter(self, x, y):
        """Мышь попала в окно"""
    
    def on_mouse_leave(self, x, y):
        """Мышь вышла из окна"""
    
    def on_mouse_motion(self, x, y, dx, dy):
        """Движение курсора"""
    
    def on_mouse_press(self, x, y, button, modifiers):
        """Нажали кнопку мышы"""
    
    def on_mouse_release(self, x, y, button, modifiers):
        """Отпустили кнопку мышы"""
    
    def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
        """Листаем колёсико мыши"""

class KeyBoardEvents:
    def on_key_press(self, symbol, modifiers):
        """Нажали кнопку клавиатуры"""
    
    def on_key_release(self, symbol, modifiers):
        """Отпустили кнопку клавиатуры"""
    
    def on_text(self, text):
        """Напечатали тектс"""
    
    def on_text_motion(self, motion):
        """Жест ввода тектса"""

    def on_text_motion_select(self, motion):
        """Жест ввода тектса выбраного"""

class WindowEvents:
    def on_activate(self):
        """Получение фокуса от окна"""

    def on_deactivate(self):
        """Потеря фокуса окна"""

    def on_close(self):
        """Закрыли окно"""
    
    def on_hide(self):
        """Скрыли окно"""
    
    def on_show(self):
        """Открыли окно"""

    def on_resize(self, width, height):
        """Изменение размера окна"""

HOLD_DELAY = 0.5

class ExtendedMouseEvents(MouseEvents):
    buttons: int = 0
    x: int = None
    y: int = None
    
    def on_mouse_position(self, x, y, dx, dy):
        pass
    
    def on_mouse_click(self, x, y, button, combo=0):
        pass

    def on_mouse_hold(self, x, y, button, combo=0):
        pass

    def on_mouse_update(self):
        pass

    