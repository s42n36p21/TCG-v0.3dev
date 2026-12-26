from tcg.game import Game, GamePhase
from tcg.context import Context
from tcg.players import PlayersManager
from tcg.history import History
from tcg.rule import Rules
from tcg.board import Board, Cell
from tcg.assembler import Assembler, CellIndex
from tcg.action import LoadState, DumpState
from core.Animator import FakeAnimator


class Simulation(Game):
    """Копия игрового уровня, для поиска сингулярностей"""
    def __init__(self, game: 'Game'):
        super().__init__()
        self.game = game
        self.shadow_context()
        self.sync_game()
        
    def clone_board(self, board: 'Board'):
        shadow_board = Board()
        asm = Assembler(shadow_board)
        def _link_cell(a, b, type=0):
            match type:
                case 0: # a --> b
                    asm.link(a, b)
                case 1: # a <-- b
                    _link_cell(b, a)
                case 2: # a <-> b
                    _link_cell(b, a)
                    _link_cell(a, b)
        
        for cell in board.buffer:
            cell: Cell
            shadow_cell = Cell()
            # shadow_cell.view.debug_shadow = 4
            shadow_cell.controller.lazy_view = True
            shadow_board.buffer.put(shadow_cell, cell.index)
            row, col = cell.position
            shadow_board.map.add(row, col, shadow_cell)
            shadow_cell.model.position = cell.position
            shadow_cell.model.index = cell.index
            
        for cell_index_0, cell in enumerate(board.buffer):
            for tl, link in enumerate(cell.model.links.partition_links):
                for linked_cell in link:
                    cell_index_1 = linked_cell.index
                    if cell_index_1 < cell_index_0:
                        continue
                    cell_a, cell_b = CellIndex(cell_index_0), CellIndex(cell_index_1)
                    _link_cell(cell_a, cell_b, tl)  
                    
        # for cell in shadow_board.buffer:
        #     cell: Cell
        #     cell.view.render()
            
        return shadow_board
    
    def sync_game(self):
        req = DumpState(self, DumpState.ALL)
        self.game.action(req)
        self.action(LoadState(self, req))
        
    def shadow_context(self):
        self.context = ctx = Context()
        ctx.game = self
        ctx.board = self.clone_board(self.game.context.board)
        ctx.players = PlayersManager(ctx).load(self.game.context.players.dump())
        ctx.rule = Rules(**self.game.context.rule.dump())
        ctx.animator = FakeAnimator()
        ctx.history =  History()
        ctx.storage = dict()
        ctx.rule.IS_SIMULATION = 1
        
    def simulate(self, step=-1):
        FAST = float('inf')
        while (self.state.PHASE == GamePhase.REACTION) and step:
            self.update(FAST)
            step -= 1