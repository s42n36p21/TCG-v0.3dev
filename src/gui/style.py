from dataclasses import dataclass, field
from collections import ChainMap
from typing import Any

# Состояния виджетов
NORMAL = 1 << 0
HOVERED = 1 << 1
FOCUSED = 1 << 2
ACTIVED = 1 << 3
DISABLED = 1 << 4 


@dataclass(frozen=True)
class Selector:
    _state: int = None
    _id: str = None
    _class: frozenset[str] = None
    _tag: str = None
    _parent: 'Selector' = None

    def serilize(self):
        return (
            self._state,
            self._id,
            self._class,
            self._tag
        )
    
    def search(self):
        if self._parent is not None:
            for parent_search in self._parent.search_self():
                for selector in self.search_self():
                    selector._parent = parent_search
                    yield selector
        yield from self.search_self()
            
    def search_self(self):
        for i in range(15, -1, -1):
            ID = self._id if i & 8 else None
            STATE = self._state if i & 4 else None
            CLASS = self._class if i & 2 else None
            TAG = self._tag if i & 1 else None
            
            if CLASS is None:
                yield Selector(
                    STATE, 
                    ID,
                    None,
                    TAG,
                )
                continue
            for c in CLASS:
                yield Selector(
                    STATE, 
                    ID,
                    frozenset([c]),
                    TAG,
                )
    
    @classmethod
    def parse(cls, expresion: str):
        expresion = expresion.strip()
        if expresion in ['*', '']:
            return Selector()
        elif '>' in expresion:
            head, _, tail = expresion.rpartition('>')
            parent = Selector.parse(head)
            selector = Selector.parse(tail)
            selector._parent = parent
            return selector
        exp, spl, state = expresion.partition(':')
        exp, spl, id_ = exp.partition('#')
        tag, spl, exp = exp.partition('.')
        class_ = exp.split('.') if exp else None
        return Selector(
            cls.parse_state(state) or None,
            id_ or None,
            frozenset(class_) if class_ else None,
            tag or None
        )
    
    @classmethod
    def parse_state(cls, exp: str):
        name = {
            'normal': NORMAL,
            'hover': HOVERED,
            'focus': FOCUSED,
            'active': ACTIVED,
            'disable': DISABLED
        }
        state = 0
        for s in exp.split(':'):
            state |= name.get(s, 0)
        return state

class NotFound:
    '''Не удалось найти элемент'''

class PropRef:
    def __init__(self, property: str):
        self.property = property

class StyleManager:

    styles_property: dict[Selector, ChainMap[str, Any]]

    def __init__(self):
        self.styles_property = {}

    def set_style(self, select: Selector, property: str, value: Any):
        target = self.styles_property.get(select, NotFound())
        if isinstance(target, NotFound):
            self.styles_property[select] = target = ChainMap()
        target[property] = value

    def add_style(self, select: Selector, property: str, value: Any):
        target = self.styles_property.get(select, NotFound())
        if isinstance(target, NotFound):
            self.styles_property[select] = target = ChainMap()
        target.maps.append({property: value})

    def get_style(self, select: Selector, property: str, default=None):
        for s in select.search():
            target = self.styles_property.get(s, NotFound())
            if isinstance(target, NotFound):
                continue
            value = target.get(property, NotFound())
            if isinstance(value, NotFound):
                continue
            elif isinstance(value, PropRef):
                return self.get_style(select, value.property, default)
            return value
        return default
    
    def del_style(self, select: Selector, property: str):
        target = self.styles_property.get(select, NotFound())
        if isinstance(target, NotFound):
            return
        del target[property]
