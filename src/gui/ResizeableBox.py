from core.Rect import Rect
from pyglet.shapes import Box
from pyglet.event import EventDispatcher

LEFT = 1 << 0
RIGHT = 1 << 1
BOTTOM = 1 << 2
TOP = 1 << 3

thickness = 5
mid = thickness 

class ResizeableBox(EventDispatcher):
    def __init__(self, x, y, w, h, color=(250,250,250,255)):
        self.rect = Rect(x,y,w,h)
        self.view = Box(x,y,w,h,thickness/2,color)
        self.select = 0
    
    def resize(self, x,y,w,h):
        self.view.position = (x, y)
        self.view.width = w
        self.view.height = h
        
        self.dispatch_event('on_box_resize', self.rect)
    
    def on_mouse_press(self, x, y, button, modifiers):  
        if abs(x - self.rect.left) < mid:
            self.select |= LEFT
        elif abs(x - self.rect.right) < mid:
            self.select |= RIGHT
        if abs(y - self.rect.bottom) < mid:
            self.select |= BOTTOM
        elif abs(y - self.rect.top) < mid:
            self.select |= TOP
    
    def on_mouse_release(self, x, y, button, modifiers):
        if not self.select:
            return
        self.rect.normalize()
        self.dispatch_event('on_box_resize', self.rect)
        self.select = 0
    
    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        if self.select & LEFT:
            self.rect.left+=dx
        if self.select & RIGHT:
            self.rect.right+=dx
        if self.select & BOTTOM:
            self.rect.bottom+=dy
        if self.select & TOP:
            self.rect.top+=dy
        
        self.resize(*self.rect.copy().normalize())
    
    def draw(self):
        self.view.draw()

ResizeableBox.register_event_type('on_box_resize')