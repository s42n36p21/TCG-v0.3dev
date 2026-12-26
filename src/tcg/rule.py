from tcg.context import IComponentWithContext
from typing import Literal
from enum import Enum, auto

class EnergyMixResolution(Enum):
    ANIHILATION = auto()
    PASS = auto()
    DOMINANT = auto()
    CURRENT = auto()
    LEADER = auto()
    
class Concede(Enum):
    PASS = auto()
    FREE = auto()
    DESTROY = auto()

from tcg.energy import Energy

class Rules(IComponentWithContext):
    """Правила игры"""
    
    HIT_AMOUNT: int = 1
    DRAIN_AMOUND: int = -1
    SHIFT_AMOUNT: int = 1
    ENERGY_MIX_RESOLUTION: EnergyMixResolution = EnergyMixResolution.DOMINANT  
    ENERGY_ANIHILATION = Energy.NEUTRAL
    SURRENDERED_ENERGY = Concede.PASS
    FROZEN_NEUTRAL: int = 1
    AGGRESSIVE_NEUTRAL: int = 0
    SHIFT_TO_NEUTRAL: int = 1
    
    BLOCK_SINGULARITY: int = 0
    BLOCK_SURROUNDED: int = 0
    BLOCK_INSULAR: int = 0
    
    NEGATIVE_POWER: int = 1
    DRAIN_NEUTRAL: int = 0
    TRANSFORM_NEGATIVE_OF_REACTION: int = 0
    HIDE_MODE: int = 0
    FOG_OF_WAR: int = 0
    NEGATIVE_HIT: int = 1
    UNDYING_MODE: int = 0
    HARDCORE_MODE: int = 0
    GRAVITY_MODE: int = 0
    ONLINE_MODE: int = 0
    FUN_MODE: int = 0
    
    REVIVAL: int = 0
    OFF_REVIVAL_ROUND: int = 50
    TEAM_TURN_QUEUE: int = 1
    TEAM_COMPENSATION: int = 1
    IS_SIMULATION: int = 0
    
    _COPY_IGNORE = [
        'IS_SIMULATION'
    ]
    
    def __init__(self, **rules):
        super().__init__()
        self.load(rules)
    
    def get(self, rule: str, default=None):
        return getattr(self, rule.upper(), default) 
    
    def set(self, rule: str, value):
        if not hasattr(self, rule):
            return True
        setattr(self, rule.upper(), value)
    
    def load(self, rules: dict):
        successfull = []
        for key, value in rules.items():
            if not hasattr(self, key):
                successfull.append(True)
            else:
                successfull.append(False)
                setattr(self, key, value)
        return successfull
    
    def dump(self):
        return {
            key.upper(): getattr(self, key)
            for key in dir(self)
            if not key.startswith('_')  # Исключаем служебные атрибуты
            and key not in self._COPY_IGNORE
            and not callable(getattr(self, key))  # Исключаем методы
            and key not in ['get', 'set', 'load', 'dump', 'context']  # Исключаем сами методы
        }
        