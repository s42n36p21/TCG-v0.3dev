
class CellVar:
    """Обращение к клетке"""

    def get(self, asm: 'Assembler') -> 'Cell':
        return

from tcg.cell import Cell
from tcg.board import Board
from typing import Type, Optional, List


class CellObj(CellVar):
    def __init__(self, cell):
        self.cell = cell

    def get(self, asm: 'Assembler'):
        return self.cell

class CellIndex(CellVar):
    def __init__(self, index):
        self.index = index

    def get(self, asm):
        try:
            return asm.board.buffer[self.index]
        except IndexError:
            return None
        
class CellPosition(CellVar):
    def __init__(self, row, col):
        self.row, self.col = row, col

    def get(self, asm):
        return asm.board.map.select(self.row, self.col)

class Assembler:
    board: Optional[Board]
    SIB: List[Cell]

    def __init__(self, board: Optional[Board]=None):
        self.board: Board = board
        self.SIB = list()
    
    def attach(self, board: Board):
        if self.board is not None:
            self.detach()
        self.board = board
    
    def detach(self):
        self.SIB.clear()
        self.board = None

    def create(self, row: int, col: int, cell_type: Type[Cell]):
        cell = cell_type()
        index = len(self.board.buffer)
        if self.SIB:
            index = self.SIB.pop()
            self.board.buffer.put(cell, index)
        else:
            self.board.buffer.append(cell)
            
        self.board.map.add(row, col, cell)
        cell.position = (row, col)
        cell.index = index 
        return cell
    
    def update(self, cell: CellVar, code: int, prop):
        '''
        0: # owner
        1: # power
        2: # set
        3: # reset
        4: # energy_stack
        5: # props
        '''
        cell = cell.get(self)
        cell: Cell
        match code:
            case 0: # owner
                cell.model.owner = prop
            case 1: # power
                cell.model.power = prop
            case 2: # set
                cell.model.modifier.set(prop)
            case 3: # reset
                cell.model.modifier.reset(prop)
            case 4: # energy_stack
                cell.model.input_stack.clear()
                cell.model.input_stack._energys.update(prop)
            case 5: # props
                cell.model.modifier.prop = prop

    def delete(self, cell: CellVar):
        cell = cell.get(self)
        index, row, col = cell.index, *cell.position
        self.board.buffer.delete(index)
        self.board.map.delete(row, col)
        self.SIB.append(index)
        
    def link(self, out_cell: CellVar, inc_cell: CellVar):
        out_cell.get(self).model.links._outgoing_links.append(inc_cell.get(self))
        inc_cell.get(self).model.links._incoming_links.append(out_cell.get(self))
        
    def unlink(self, out_cell: CellVar, inc_cell: CellVar):
        out_cell.get(self).model.links._outgoing_links.remove(inc_cell.get(self))
        inc_cell.get(self).model.links._incoming_links.remove(out_cell.get(self))
        
        