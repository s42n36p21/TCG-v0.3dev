from core.tools.logger import tcg_log

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from tcg.action import Action
    

from enum import Enum, auto

from tcg.context import IComponentWithContext
from tcg import cell as _cell
from tcg.cell import CellModifier 
from tcg.energy import ENERGY_PLAYER
from tcg.history import History
from collections import Counter
from tcg.resource_manager import asset_manager, UPDATE_DELAY


class Game:
    pass

class GamePhase(Enum):
    DEFAULT = auto()
    BUILD = auto()
    READY = auto()
    WATING = auto()
    REACTION = auto()
    FINISH = auto()
    EDIT = auto()
    
class GameState:
    """Состояние игры или же фаза"""

    PHASE: GamePhase
    master: 'Game'
    
    def __init__(self, master: 'Game'):
        self.master = master
        self.init()
        
    def init(self):
        pass
    
    def action(self, action: 'Action'):
        return action.process(self)
    
    def update(self, dt):
        return
    
    def switch_state(self, state: 'GameState'):
        self.master.state = state(self.master)

class GameStateWating(GameState):
    PHASE = GamePhase.WATING

class GameStateReaction(GameState):
    PHASE = GamePhase.REACTION
    interruption: bool
    delay: int
        
    def init(self):
        super().init()
        self.delay = 0
        self.task = self.fast_reaction_pipeline() if self.master.context.rule.IS_SIMULATION else self.reaction_pipeline()
        self.interruption = False
    
    def fast_reaction_pipeline(self):
        yield
        context = self.master.context
        cells: list[_cell.Cell] = list(context.board.buffer)
        
        is_reactive_state = False
        for cell in cells:
            stable_test = cell.controller.transfer_animation(context)
            is_reactive_state = is_reactive_state or not stable_test
        
        call_back = []
        for cell in cells:
            cell.controller.reaction(context, call_back)
        for call in call_back:
            call()
    
        owners: Counter[_cell.Energy] = Counter() 
        for cell in cells:
            owner = cell.controller.fill(context)
            owners.update({owner: 1})
            
        # for cell in cells: # HACK
        #     cell.view.update()
            
        self.master.context.players.check_alive(owners)
        if self.master.context.players.check_gameover():
            self.game_over()
        elif (not is_reactive_state) or self.interruption:
            if self.PHASE == GamePhase.REACTION:
                self.switch_state(GameStateWating)
            self.master.context.players.next()
        else:
            self.switch_state(GameStateReaction)
        
        self.task = None
        yield
    
    def write_position_history(self, end=True):
        context = self.master.context
        from tcg.action import DumpState
        from tcg.history import Position, Trace
        ds = DumpState(self, DumpState.ALL)
        context.game.action(ds)
        
        if end:
            context.history.write(Position(
            ds
            ))
        else:
            context.history.write(Trace(
            ds
            ))
    
    def write_await_history(self):
        context = self.master.context
        from tcg.history import AwateTurn
        context.history.write(AwateTurn(context.players.current().game_id))
        
    def reaction_pipeline(self):
        yield
        context = self.master.context
        cells: list[_cell.Cell] = list(context.board.buffer)
        
        is_reactive_state = False
        for cell in cells:
            stable_test = cell.controller.transfer_animation(context)
            is_reactive_state = is_reactive_state or not stable_test
        
        if is_reactive_state:
            asset_manager.sounds['reaction'].play()
        
        while self.delay < UPDATE_DELAY:
            yield
        
        call_back = []
        for cell in cells:
            cell.controller.reaction(context, call_back)
        for call in call_back:
            call()
        
        tcg_log.debug('СОСТОЯНИЕ ДОСКИ ПОСЛЕ ВЗРЫВА'+context.board.debug_cells())
        
        owners: Counter[_cell.Energy] = Counter() 
        for cell in cells:
            owner = cell.controller.fill(context)
            owners.update({owner: 1})
        
        tcg_log.debug('СОСТОЯНИЕ ДОСКИ ПОСЛЕ ЗАПОЛНЕНИЯ'+context.board.debug_cells())
        
        golden = set()
        for cell in cells: # HACK
            cell.view.update()
            if cell.model.modifier.have(CellModifier.GOLD):
                golden.add(cell.model.owner)
        if (len(golden) == 1) and golden.pop().is_player():
            self.game_over(2) # TODO
            self.interruption = True
            
        self.master.context.players.check_alive_and_remove(owners)
        if self.master.context.players.check_gameover():
            self.game_over(1)
        elif (not is_reactive_state) or self.interruption:
            if self.PHASE == GamePhase.REACTION:
                self.switch_state(GameStateWating)
            self.master.context.players.next()
            self.write_position_history()
            self.write_await_history()
            
        else:
            self.switch_state(GameStateReaction)
            self.write_position_history(False)
        
        self.task = None
        yield
    
    def game_over(self, type=0):
        from tcg.history import Win
        self.write_position_history()
        self.switch_state(GameStateFinish)
        if self.master.context.rule.IS_SIMULATION:
            return
        tcg_log.info('Игра окончена')
        asset_manager.sounds['game_over'].play()
        self.master.context.history.write(Win(
            self.master.context.players.get_winers(),
            type
        ))
        
    def update(self, dt):
        super().update(dt)
        self.delay += dt
        if self.task:
            next(self.task)


class GameStateFinish(GameState):
    PHASE = GamePhase.FINISH

class GameStateEdit(GameState):
    PHASE = GamePhase.EDIT
    prev_state: GameState
    
    def __init__(self, master):
        from tcg.editor import Editor
        super().__init__(master)
        self.editor = Editor()
        self.editor.attach(self.master.context)
    
    def resum(self):
        return self.switch_state(self.prev_state)

class GameStateCustom(GameState):
    """Предназначенно для особой обработки"""
    PHASE = GamePhase.DEFAULT
    
    def init(self):
        super().init()
        self.handler = lambda a, s, d : None

    def action_handler(self, handler):
        self.handler = handler

    def action(self, action):
        default = super().action
        return self.handler(action, self, default)

class Game(IComponentWithContext):
    """Объект игры"""
    
    state: GameState
    
    def __init__(self):
        super().__init__()
        self.state = GameStateWating(self)
        
    def update(self, dt):
        """Обновление мира"""
        return self.state.update(dt)
    
    def phase(self):
        """Текущая фаза игры"""
        return self.state.PHASE
        
    def action(self, action: 'Action'):
        return self.state.action(action)

