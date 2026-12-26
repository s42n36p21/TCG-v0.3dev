from enum import Enum, auto
from dataclasses import dataclass
from typing import Dict

class Symbol(Enum):
    A = auto()
    B = auto()

class State(Enum):
    pass

class Move(Enum):
    left = auto()
    center = auto()
    right = auto()

class Cell:
    left: 'Cell' = None
    right: 'Cell' = None
    symbol: Symbol
    
    def __init__(self, symbol: Symbol):
        self.symbol = symbol

class Pipeline:
    current: Cell
    default_symbol: Symbol
    
    def __init__(self, default_symbol: Symbol):
        self.current = Cell(default_symbol)
        self.default_symbol = default_symbol
    
    def head(self):
        return self.current
    
    def move(self, move: Move):
        next = self.current
        match move:
            case Move.left:
                next = next.left or self._new_cell(move)
            case Move.right:
                next = next.right or self._new_cell(move)
        self.current = next            

    def _new_cell(self, move: Move):
        next = Cell(self.default_symbol)
        match move:
            case Move.left:
                self.current.left = next
                next.right = self.current
            case Move.right:
                self.current.right = next
                next.left = self.current
        return next
    
    
@dataclass
class Instruction:
    state: State
    symbol: Symbol

@dataclass
class Execution:    
    next_state: State
    next_symbol: Symbol
    move: Move
    
class Program:
    instructions: Dict[Instruction, Execution]

    def __init__(self):
        self.instructions = dict()

    def define(self, state: State, symbol: Symbol, next_state: State, next_symbol: Symbol, move: Move = Move.center):
        self.instructions[Instruction(state, symbol)] = Execution(next_state, next_symbol, move)
    
    def execute(self, state: State, symbol: Symbol):
        return self.instructions[Instruction(state, symbol)]
    
class TM:
    pipeline: Pipeline
    program: Program
    state: State
    
    start_state: State
    finish_state: State
        
    def __init__(self, pipeline: Pipeline, program: Program, start_state: State, finish_state: State):
        self.pipeline = pipeline
        self.program = program
        self.start_state = self.state = start_state
        self.finish_state = finish_state
    
    def update(self):
        if self.state == self.finish_state:
            return True
        
        result = self.program.execute(self.state, self.pipeline.head().symbol)
        self.state = result.next_state
        self.pipeline.head().symbol = result.next_symbol
        self.pipeline.move(result.move)

        return False
    
def get_room(string):
    x,y,z,x2,y2,z2,room = map(int, map(float,string.split()))
    if x > x2:
        x,x2=x2,x
    if y > y2:
        y,y2=y2,y
    if z > z2:
        z,z2=z2,z
    return f'scoreboard players set @a[x={x},dx={x2-x},y={y},dy={y2-y},z={z},dz={z2-z}] Room {room}'

while 1:
    print(get_room(input()))