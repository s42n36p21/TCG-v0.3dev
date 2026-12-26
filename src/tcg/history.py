from tcg.context import IComponentWithContext
from dataclasses import dataclass
from tcg.context import *
from enum import Enum

class Notation:
    pass

class Record:
    """Запись в историю"""
    def dump(self):
        return str(self.__class__.__name__)


class Start(Record):
    """Информация о партии"""
    board: int # Доска
    players: int # Учасники игры (их очередь ходов)
    rules: int # Установленные правила

    from tcg.level import ConverterRCTL
    CONVERTER = ConverterRCTL
    
    def __init__(self, board: 'Board', players: 'PlayersManager', rules: 'Rules'):

        converter = self.CONVERTER() 
        converter.attach(board)
        
        self.board = converter.dump()
        self.players = players.dump()
        self.rules = rules.dump()
        self._original_board = board

    def load(self):
        return
    
    def dump(self):
        return 

class AwateTurn(Record):
    """Ожидание хода игрока"""
    player: int
    def __init__(self, player):
        super().__init__()
        self.player = player

class Turn(Record):
    """Ход игрока"""
    player: int
    move_type: str
    value: int

    def __init__(self, player, move_type, value):
        super().__init__()
        self.player = player
        self.move_type = move_type
        self.value = value
    
    def letter_notation(self, value):
        from string import ascii_lowercase, ascii_uppercase
        alphabet = ascii_lowercase
        size = len(alphabet)
        result = ''
        while value > 0:
            value, x = divmod(value-1, size)
            result = alphabet[x] + result
        return result
    
    def render(self, move=(0,0), react=False):
        '—'
        dr, dc = move
        from tcg.cell import Cell
        
        l = "'" if react else ''
        
        match self.move_type:
            case 'hit':
                cell: Cell = self.value
                row, col = cell.model.position
                return f'{self.letter_notation(col+dc)}{row+dr}{l}'
            case 'drain':
                cell: Cell = self.value
                row, col = cell.model.position
                return f'!{self.letter_notation(col+dc)}{row+dr}{l}'
            case 'shift':
                cell, cell2 = self.value
                row, col = cell.model.position
                row2, col2 = cell2.model.position
                return f'{self.letter_notation(col+dc)}{row+dr}—{self.letter_notation(col2+dc)}{row2+dr}{l}'
        return '?'
        
        match self.move_type:
            case 'hit':
                cell: Cell = self.value
                row, col = cell.model.position
                return f'{row+dr}-{col+dc}'
            case 'drain':
                cell: Cell = self.value
                row, col = cell.model.position
                return f'{row+dr}-{col+dc}#'
            case 'shift':
                cell, cell2 = self.value
                row, col = cell.model.position
                row2, col2 = cell2.model.position
                return f'{row+dr}-{col+dc}-{row2+dr}-{col2+dc}'
        return '?'
    
class Position(Record):
    """Позиция в игре"""
    position: int

    def __init__(self, position):
        super().__init__()
        self.position = position
    
class Trace(Record):
    """Трасировка позиций в ходе реакций"""
    position: int

    def __init__(self, position):
        super().__init__()
        self.position = position

class Lose(Record):
    """Игрок вылетел из игры"""
    player: int
    def __init__(self, player):
        super().__init__()
        self.player = player


class Resign(Record):
    """Игрок решил сдаться игры"""
    player: int
    def __init__(self, player):
        super().__init__()
        self.player = player
    
class Meta(Record):
    """Дополнительные данные"""

class Round(Record):
    """Следующий раунд"""

class AltWay(Record):
    path: Record

    def __init__(self):
        self.path = None

class Win(Record):
    """Выйгришь"""
    players: int
    win_type: int
    def __init__(self, player, win_type):
        super().__init__()
        self.player = player
        self.win_type = win_type
    
class History(IComponentWithContext):
    """История игры"""
    records: list[Record]

    def __init__(self):
        super().__init__()
        self.records = []

    def write(self, record: Record):
        self.records.append(record)
    
    def finish(self):
        prev = self.records
        self.records = []
        return prev

    def dump(self):
        return '\n'.join([r.dump() for r in self.records])
    
    def load(self, history):
        return
    
class HistoryTable:
    def __init__(self, history=None):
        self.history = history or History()
    
    def get(self, type=None, offset=0, fromend=False):
        lst = self.history.records[offset:] if not fromend else self.history.records[:len(self.history.records)-offset]
        
        for record in lst:
            if isinstance(record, type):
                return self.history.records.index(record)
    
    def init(self, data: dict = {}):
        
        self.players_number = self.history.records
        start: Start = self.get(Start)
        left, bottom = float('inf'),float('inf')
        for cell in self.history.records[start]._original_board.buffer:
            row, col = cell.model.position
            left = min(row, left)
            bottom = min(col, bottom)
        self.point = 1-left, 1-bottom
        p, q = self.history.records[start].players
        self.size = len(q)
        self.queue = q.copy()
        self.names = data.get('names')
        from gui.widget import BaseWidget, Button
        self.table: BaseWidget = data.get('table')
        self.round = 1
        self.last_update = 0
        self.current_button = None
        self.snapshots: list[tuple[Position, Position]] = []
        self.batch = self.table.get_root().batch
        
        self.round_col = BaseWidget(self.table, 'history-table-column')
        for i in q:
            col = BaseWidget(self.table, 'history-table-column')
            Button(col, "history-table-cell", text=self.names.get(i, 'ID='+str(i))).render(self.batch)
        
        Button(self.table.children[1], "history-table-cell", widget_id='await-turn', text='...') .render(self.batch)
            
        Button(self.round_col, "history-table-cell", text='::').render(self.batch)
        Button(self.round_col, "history-table-cell", text='1.').render(self.batch)
        self.table.get_root().resize()
        
    def add_commit(self, calc_round: int, index: int, turn: Turn, turn_index):
        pl: AwateTurn = self.get(AwateTurn, turn_index)
        if pl is None:
            return
        rf = not (isinstance(self.history.records[turn_index+1], Position) and isinstance(self.history.records[turn_index+2], Position))            
        
        from gui.ui_scene import Root, BaseWidget
        from gui.widget import Text
        elem = Root.get_element(self.table, 'await-turn')
        elem: BaseWidget
        elem._id = f'commit-{index}'
        elem.children[0]._id = f'commit-{index}'
        start = self.table.children.index(elem.parent)
        text: Text = elem.children[0]
        print(text.parent.get_select())
        text.update_text(turn.render(self.point, rf))
        
        col = self.queue.index(self.history.records[pl].player) + 1
        
        from gui.widget import BaseWidget, Button
        new = Button(self.table.children[col], "history-table-cell", widget_id='await-turn', text='...')
        new.render(self.batch)
        end = self.table.children.index(new.parent)
        if start > end:
            self.round += 1
            if 1:    
                for i in range(start+1, self.size+1):
                    Button(self.table.children[i], "history-table-cell", text='=').render(self.batch)
                for i in range(1, end):
                    Button(self.table.children[i], "history-table-cell", text='=').render(self.batch)
            Button(self.table.children[0], "history-table-cell", text=f'{self.round}.').render(self.batch)
        else:
            for i in range(start+1, end):
                Button(self.table.children[i], "history-table-cell", text='=').render(self.batch)
        
        self.table.get_root().resize()
        
    def update(self):
        while self.last_update < len(self.history.records):
            turn = self.get(Turn, self.last_update)
            if turn is None:
                self.last_update = len(self.history.records)
                continue
            
            turn_ = self.history.records[turn]
            turn_: Turn
            
            calc_round = float('inf')
            for col in self.table.children[1:]:
                calc_round = min(len(col.children), calc_round) 


            
            begin = self.get(Position, turn+1)
            end = self.get(Position, turn+2)
            if end is None:
                self.last_update = turn
                return
            
            self.snapshots.append([self.history.records[begin], self.history.records[end]])
            index = len(self.snapshots) - 1
            self.add_commit(
                calc_round, index, turn_, turn
            )
            
            self.last_update = min(turn + 1, len(self.history.records))
            