from pyglet.math import Vec2

def points(x, y):
    return (x, y), (x+1, y), (x, y+1), (x+1, y+1), 

def frag_range(x, y, width, height):
    for xx in range(int(x), int(x+width)):
        for yy in range(int(y), int(y+height)):
            yield (xx, yy)

def circle(x, y, d):
    xx, yy, d = map(float, [x, y, d])
    r = d // 2
    cx = xx + r + 0.5
    cy = yy + r + 0.5
    for x, y in frag_range(xx, yy, d, d):
        a = (x + 0.5) - cx
        b = (y + 0.5) - cy
        t = ((a*a + b*b) <= r*r)
        yield (x, y, t)
        
def rect(x, y, x2, y2):
    x, y, x2, y2 = map(float, [x, y, x2, y2])
    xx, yy = min(x, x2), min(y, y2)
    w, h = max(x, x2) - xx, max(y, y2) - yy
    for x, y in frag_range(xx, yy, w, h):
        t = 1
        yield (x, y, t)
        
def frame(x, y, x2, y2, s):
    x, y, x2, y2, s = map(float, [x, y, x2, y2, s])
    xx, yy = min(x, x2), min(y, y2)
    w, h = max(x, x2) - xx, max(y, y2) - yy
    for x, y in frag_range(xx, yy, w, h):
        t = not(xx+s <= x < xx+w-s) or not(yy+s <= y < yy+h-s)
        yield (x, y, t)
        
def triangle(x, y, x2, y2, x3, y3):
    x, y, x2, y2, x3, y3 = map(float, [x, y, x2, y2, x3, y3])
    xx, yy = min(x, x2, x3), min(y, y2, y3)
    w, h = max(x, x2, x3) - xx, max(y, y2, y3) - yy
    
    for px, py in frag_range(xx, yy, w, h):
        # Векторное произведение (знак определяет сторону)
        d1 = (px - x) * (y2 - y) - (py - y) * (x2 - x)
        d2 = (px - x2) * (y3 - y2) - (py - y2) * (x3 - x2)
        d3 = (px - x3) * (y - y3) - (py - y3) * (x - x3)
        
        # Если все знаки одинаковы (или равны 0) — точка внутри
        has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
        has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
        
        t = 1 if not (has_neg and has_pos) else 0
        yield (px, py, t)