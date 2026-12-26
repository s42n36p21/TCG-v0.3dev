from typing import Any
from json import load, dump
from dataclasses import dataclass
from typing import Iterator
from tcg.board import Board
from tcg.assembler import Assembler, CellIndex
from time import time   
from tcg.cell import Cell
from tcg.cell import CellModifier as _CM

VERSION = '0.0.3'

class Scheme:
    """Схема для построения уровня"""
    scanfmt: str
    data: dict[str, Any]
    
    def __init__(self, level_data: dict):
        self.data = level_data.get('scheme')
        self.scanfmt = self.data.get('scanfmt')
    
    def is_valid(self):
        """Проверка коректности данных"""
    
    def dump(self):
        return self.data
    
class ScemeRCTL(Scheme):
    """
    Устаревший формат v0.0.2.
    Обязательно есть ROW COL для cells,
    CI0 CI1 TL для links
    Опционально TC - тип клетки
    Разделитель - `\\`
    """
    
    class DataBlock:
        def __init__(self, *titles):
            self.titles = titles
        
        def size(self):
            return len(self.titles)
        
        def scan(self, *args):
            return dict(zip(self.titles, args))
    
    def is_valid(self):
        fmt = self.scanfmt.split()
        
        for token in []:
            if token not in fmt:
                return
        
        if 'cells' not in self.data:
            return
        
        if 'links' not in self.data:
            return
        
        return True
    
    def cells(self):
        block = self.DataBlock(*self.scanfmt.split('\\')[0].split())
        cells_string: str = self.data.get('cells', '')
        read_iter = iter(cells_string.split())
        read = zip(*([read_iter]*block.size()))
        
        for args in read:
            yield block.scan(*args)    
    
    def links(self):
        block = self.DataBlock(*self.scanfmt.split('\\')[1].split())
        links_string: str = self.data.get('links', '')
        read_iter = iter(links_string.split())
        read = zip(*([read_iter]*block.size()))
        
        for args in read:
            yield block.scan(*args)   
    
class ScemeCLDG(Scheme):
    """
    Сompact Level DataGram
    """
    
class LevelProperty:
    """Вспомогательные метки для информации об уровне"""
    def dump(self):
        return None
    
    
@dataclass
class Level:
    """Уровень (карта)"""
    version: str = None
    name: str = ''
    creation_time: float = None
    description: str = None
    author: str = None
    property: LevelProperty = None
    scheme: Scheme = None
    builder: 'Builder' = None
    
class Builder:
    """Строим уровень"""
    scheme: Scheme
    board: Board
    asm: Assembler
    build_task: Iterator
    done: bool
    timeout: float
    
    class_build_task = None 
    
    def __init__(self):
        self.board = None
        self.asm = Assembler()
        self.build_task = None
        self.done = True
        self.timeout = 0
    
    def attach(self, board: Board):
        self.board = board
        self.asm.attach(board)
    
    def detach(self):
        self.stop()
        self.asm.detach()
        self.board = None
        
    def stop(self):
        self.done = True
        self.build_task = None
        
    def start(self):
        self.done = False
        self.setup_build_task()
    
    def setup_build_task(self):
        self.build_task = self._build_pipeline()
        
    def _build_pipeline(self):
        yield
    
    def build(self):
        if self.done:
            return True
        timeout = self.timeout
        
        if not timeout:
            for _ in self.build_task:
                pass
            self.stop()
            return True

        now = time()
        while timeout > (time() - now):
            try:
                next(self.build_task)
            except StopIteration:
                self.stop()
                return True

class BuilderRCTL(Builder):
    scheme: ScemeRCTL
    
    def setup_build_task(self):
        self.build_task = self._build_pipeline()

    def _build_pipeline(self):
        yield from self._setup_cells()
        yield from self._link_cells()
        yield from self._render_cells()
        
    def _setup_cells(self):
        for cell_data in self.scheme.cells():
            row = int(cell_data.get('ROW'))
            col = int(cell_data.get('COL'))
            cell_type = int(cell_data.get('TC', 0))
            cell = self.asm.create(row, col, Cell)
            self.asm.update(cell, 5, self.get_cell_props(cell_type))
            # self.asm.update(cell, 5, {_CM.CLOSED, _CM.TOUGH, _CM.VOID, _CM.GOLD}) # HACK TEST
            # from random import randint
            # from tcg.energy import Energy
            # cell.model.owner = Energy(randint(3, 8+2)) if randint(0, 10) < 11 else Energy.NEUTRAL
            # if cell.model.owner != Energy.NEUTRAL:
            #     cell.model.power = randint(1, 4)
                
            yield
    
    def get_cell_type(self, index: int):
        return Cell

    def get_cell_props(self, code: int):
        return set(ConverterRCTLE.TYPE_CODE.get(code, [_CM.UNKNOWN]))
    
    def _link_cells(self):
        for cell_data in self.scheme.links():
            ci0 = int(cell_data.get('CI0'))
            ci1 = int(cell_data.get('CI1'))
            type_link = int(cell_data.get('TL'))
            self._link_cell(CellIndex(ci0), CellIndex(ci1), type_link)
            yield
    
    def _link_cell(self, a, b, type=0):
        match type:
            case 0: # a --> b
                self.asm.link(a, b)
            case 1: # a <-- b
                self._link_cell(b, a)
            case 2: # a <-> b
                self._link_cell(b, a)
                self._link_cell(a, b)
        
    def _render_cells(self):
        for cell in self.board.buffer:
            cell.view.render()
            
            # if cell.model.position in REPLACE:
            #     from tcg.energy import Energy
            #     text, color = REPLACE.get(cell.model.position)
            #     cell.model.owner = Energy(color)
            #     cell.view.display_sensor(text)
            
            yield

REPLACE = {
    (+2, -4+3): ('T', 1),
    (+2, -3+3): ('H', 1),
    (+2, -2+3): ('E', 1),
    (+1, +1-1): ('C', 3),
    (+1, +2-1): ('E', 4),
    (+1, +3-1): ('L', 5),
    (+1, +4-1): ('L', 6),
    (+1, +5-1): ('S', 1),
    (-1+1, -2+3): ('G', 7),
    (-1+1, -1+3): ('A', 8),
    (-1+1,  0+3): ('M', 9),
    (-1+1, +1+3): ('E', 10),
}

class Converter:
    """Создаем схему по игровой карте"""
    
    scheme: Scheme
    board: Board
    
    def __init__(self):
        self.product = None
        self.board = None
        
    def attach(self, board: Board):
        self.board = board
    
    def detach(self):
        self.board = None
    
    def dump(self):
        return Scheme({})

class ConverterRCTL(Converter):
    def dump(self):
        return Scheme({"scheme":{
            'scanfmt': 'ROW COL\\ CI0 CI1 TL',
            **self._serialize()
        }})
    
    def _serialize(self):
        return {
            "cells": self._p_cells(),
            "links": self._p_links()
        }
    
    def _p_cells(self):
        return ' '.join([
            str(coord) for cell in self.board.buffer for coord in cell.position 
        ])
    
    def _p_links(self):
        links = []
        for cell_index_0, cell in enumerate(self.board.buffer):
            for tl, link in enumerate(cell.model.links.partition_links):
                for linked_cell in link:
                    cell_index_1 = linked_cell.index 
                    if cell_index_1 < cell_index_0:
                        continue
                    links.append(f'{cell_index_0} {cell_index_1} {tl}')
        return ' '.join(links)

'''
[Cell, CloseCell, 
VoidCell, ProtectedCell,
MagicCellPortA, MagicCellPortB,
MagicCellPortC, MagicCellPortD,
MagicCellPortE,MagicCellPortF,
LogicCell]

'''


class ConverterRCTLE(ConverterRCTL):
    
    TYPE_CODE = {
        1: [_CM.CLOSED],
        2: [_CM.VOID],
        3: [_CM.PROTECTED],
        4: [_CM.PROTECTED],
        5: [_CM.PROTECTED],
        6: [_CM.PROTECTED],
        7: [_CM.PROTECTED],
        8: [_CM.PROTECTED],
        9: [_CM.PROTECTED],
        10:[_CM.LOGICAL],
        0: [],
    }

    def _identify_cell(self, cell: Cell):
        for code, prop in self.TYPE_CODE.items():
            if cell.model.modifier.prop == set(prop):
                return code
        for code, prop in self.TYPE_CODE.items():
            if cell.model.modifier.prop >= set(prop):
                return code
        return 0

    def _p_cells(self):
        cells = []
        for cell in self.board.buffer:
            row, col = cell.position
            cells.append(f'{row} {col} {self._identify_cell(cell)}')
        return ' '.join(cells)

class Version:
    def __init__(self, data):
        self.major, self.minor, self.patch = map(int, data.get('version').split('.'))

    def __str__(self):
        return f'{self.major}.{self.minor}.{self.patch}'
        
class Saver:
    """Сохранение уровня"""
    def save(self, path, level: Level):
        data = {
            "meta": {
                "version": level.version,
                "name": level.name,
                "creation_time": level.creation_time,
                "description": level.description,
                "author": level.author,
                "property": level.property.dump()
            },
            "scheme": level.scheme.dump()
        }
        return self.dump_json_file(path, data)
        
    def dump_json_file(self, path, data):
        with open(path, 'w', encoding='utf-8') as file:
            dump(data, file, ensure_ascii=False, indent=4)
    
class Loader:
    """Загрузка уровня"""

    def __init__(self):
        pass
    
    def load_json_file(self, path):
        with open(path, 'r', encoding='utf-8') as file:
            return load(file)
    
    def get_data(self, string: str):
        if isinstance(string, dict):
            return string
        elif isinstance(string, str):
            return self.load_json_file(string)
    
    def load(self, path: str):
        data: dict = self.get_data(path)
        
        if 'version' not in data.get('meta', {}):
            raise ValueError("Не удалось установить версию файла уровня")
        
        version = Version(data.get('meta'))
        
        if version.major < 1:
            return self.create_level_0(data)
        
        elif version.major == 1:
            pass
        
        elif version.major > 1:
            raise ValueError(f"Не удалось считать данные, из-за несовместимости версий, обновите версию игры")
        
    def create_level_0(self, data: dict):
        meta: dict = data.get('meta')
        return Level(
            version=meta.get('version'),
            name=meta.get('name', '<без названия>'),
            creation_time=meta.get('creation_time'),
            description=meta.get('description'),
            author=meta.get('author'),
            property=meta.get('property'),
            scheme=ScemeRCTL(data),
            builder=BuilderRCTL()
        )
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
    