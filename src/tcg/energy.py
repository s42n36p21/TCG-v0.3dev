from enum import IntEnum, auto, Enum
from collections import Counter
from tcg.context import Context

class Energy(Enum):
    NEUTRAL = auto()
    OTHER = auto()

    P1 = auto()
    P2 = auto()
    P3 = auto()
    P4 = auto()
    P5 = auto()
    P6 = auto()
    P7 = auto()
    P8 = auto()

    def get_color(self):
        return ENERGY_COLOR[self]
    
    def is_player(self):
        return self in ENERGY_PLAYER
    
    def is_neutral(self):
        return self == Energy.NEUTRAL
    
    def is_other(self):
        return self == Energy.OTHER
    
    def is_system(self):
        return self.is_neutral() or self.is_other()

ENERGY_COLOR = {
    Energy.NEUTRAL: (250,250,250),
    Energy.OTHER: (132,132,132),
    
    Energy.P1: (255, 150, 150),    # Теплый розовый
    Energy.P2: (150, 255, 150),    # Светло-лаймовый
    Energy.P3: (150, 150, 255),    # Лавандово-синий
    Energy.P4: (255, 255, 150),    # Солнечный желтый
    Energy.P5: (255, 150, 255),    # Орхидея
    Energy.P6: (150, 255, 255),    # Аквамарин
    Energy.P7: (255, 200, 100),    # Апельсиновый
    Energy.P8: (100, 115, 255) 
    }


ENERGY_SYSTEM = {Energy.NEUTRAL, Energy.OTHER}
ENERGY_PLAYER = {Energy.P1, Energy.P2, Energy.P3, Energy.P4, Energy.P5, Energy.P6, Energy.P7, Energy.P8}

from tcg.rule import EnergyMixResolution

class EnergyStack:
    _energys: Counter['Energy']
    
    EMPTY_ENERGY = None

    def __init__(self):
        self._energys = Counter()

    def push(self, context: Context, energy: Energy, amount: int = 1):
        self._energys.update({energy: amount})
    
    def pop(self, context: Context):
        count = len(self._energys)
        if not count:
            return self.EMPTY_ENERGY, 0
        elif count == 1:
            return self._energys.most_common(1)[0]
        return self.mix(context), self._energys.total()
        
    def mix(self, context: Context):
        EMR = context.rule.ENERGY_MIX_RESOLUTION

        match EMR:
            case EnergyMixResolution.ANIHILATION:
                return context.rule.ENERGY_ANIHILATION
            case EnergyMixResolution.PASS:
                return self.EMPTY_ENERGY
            case EnergyMixResolution.DOMINANT:
                energy = self.dominant()
                if energy is None:
                    return context.rule.ENERGY_ANIHILATION
                return energy
            case EnergyMixResolution.LEADER:
                raise ValueError('Не реализованно')
            case EnergyMixResolution.CURRENT:
                return context.players.current().energy
    
    def dominant(self):
        first, second = Counter({
            energy: abs(count) for energy, count in self._energys.items() 
            }).most_common(2)
        if first[1] == second[1]:
            return None
        return first[0]
    
    def clear(self):
        self._energys.clear()
        
    def __repr__(self):
        return str(dict(self._energys))