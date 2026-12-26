from dataclasses import dataclass
from pyglet.window.key import MOD_SHIFT, MOD_CTRL, MOD_ALT
from typing import Optional, Callable, Dict, NamedTuple 
from collections import ChainMap



VALID_MODIFIERS = (MOD_SHIFT|MOD_CTRL|MOD_ALT)

class HotKey(NamedTuple):
    symbol: int
    modifiers: int = 0 
    
class HotKeyManager:
    hot_keys: Dict[HotKey, Callable]

    def __init__(self):
        self.hot_keys = dict()

    def on_key_press(self, symbol, modifiers):
        modifiers &= VALID_MODIFIERS
        handler = self.hot_keys.get(HotKey(symbol, modifiers), self.default_handler)
        handler()
    
    def on_key_release(self, symbol, modifiers):
        return

    def default_handler(self):
        return

    def add(self, hot_key: HotKey, handler: Callable):
        self.hot_keys[hot_key] = handler

    def remove(self, hot_key: HotKey):
        self.hot_keys[hot_key] = self.default_handler

    def complete_handle(self):
        return

class HotKeyListener:
    listener_gather: HotKey
    listened_keys: HotKey

    def __init__(self):
        pass

    def listen(self):
        pass