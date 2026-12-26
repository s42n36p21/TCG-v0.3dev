from core.tools.logger import tcg_log

class Action:
    """Действие или событие"""
    owner: 'Any'
    done: bool = False
    record: 'Signal' = None
    
    def __init__(self, owner: 'Any'):
        self.owner = owner
    
    def process(self, target: 'Any'):
        return

    def get_context(self, target: 'GameState'):
        return target.master.context

class Signal:
    """Возможный ответ инициатору действия"""

class Receiver:
    """Принимает возможные сигналы, нужен как прослойка"""

from typing import Any
from tcg.assembler import CellVar, CellPosition
from tcg.game import GameState, Game, GamePhase, GameStateWating, GameStateReaction, GameStateEdit
from tcg.players import Player

class GameMove(Action):
    """Ход игрока"""

    def turn_data(self, context):
        return

    def turn(self, target: GameState):
        context = self.get_context(target)

        context.history.write(Turn(
            context.players.current().game_id, self.__class__.__name__.lower(), self.turn_data(context)
        ))

        ds = DumpState(self, DumpState.ALL)
        context.game.action(ds)
        
        context.history.write(Position(
            ds
        ))
    
class Hit(GameMove):
    owner: Player
    
    def __init__(self, owner: Player, cell: CellVar, force=False):
        super().__init__(owner)
        self.cell_var = cell
        self.force = force

    def turn_data(self, contex):
        return self.cell_var.get(contex)
    
    def process(self, target: GameState):
        context = self.get_context(target)
        log = not context.rule.IS_SIMULATION
        # log = True # HACK
        if context.game.phase() != GamePhase.WATING:
            if log:
                tcg_log.debug('Была попытка походить в неправильную фазу')
            return 
        
        if not self.force and (context.players.current() != self.owner):
            if log:
                tcg_log.debug('Сейчас не очередь этого игрока')
            return 
        
        cell = self.cell_var.get(context)
        if cell is None:
            if log:
                tcg_log.debug('Клекта отсутствует на доске')
            return
        
        if cell.controller.can_hit(context, self.owner):
            if log:
                tcg_log.info('Игрок может походить в эту клетку, воспроизводиться ход')
            cell.controller.hit(context, self.owner)
            self.turn(target)
            context.game.state.switch_state(GameStateReaction)
            if log:
                tcg_log.debug('СОСТОЯНИЕ ДОСКИ ДО РЕАКЦИИ'+context.board.debug_cells())
            self.done = True
        else:
            if log:
                tcg_log.debug(f'Клетка {cell}')
            if log:
                tcg_log.debug(f'Игрок {self.owner.energy}')
            cell.controller.error_blink(context)

class Drain(GameMove):
    owner: Player
    
    def __init__(self, owner: Player, cell: CellVar, force=False):
        super().__init__(owner)
        self.cell_var = cell
        self.force = force

    def turn_data(self, contex):
            return self.cell_var.get(contex)
    
    def process(self, target: GameState):
        context = self.get_context(target)
        log = not context.rule.IS_SIMULATION
        # log = True # HACK
        if context.game.phase() != GamePhase.WATING:
            if log:
                tcg_log.debug('Была попытка походить в неправильную фазу')
            return 
        
        if not self.force and (context.players.current() != self.owner):
            if log:
                tcg_log.debug('Сейчас не очередь этого игрока')
            return 
        
        cell = self.cell_var.get(context)
        if cell is None:
            if log:
                tcg_log.debug('Клекта отсутствует на доске')
            return
        
        if cell.controller.can_drain(context, self.owner):
            if log:
                tcg_log.info('Игрок может походить в эту клетку, воспроизводиться ход')
            cell.controller.drain(context, self.owner)
            context.game.state.switch_state(GameStateReaction)
            self.turn(target)
            if log:
                tcg_log.debug('СОСТОЯНИЕ ДОСКИ ДО РЕАКЦИИ'+context.board.debug_cells())
            self.done = True
        else:
            if log:
                tcg_log.debug(f'Клетка {cell}')
            if log:
                tcg_log.debug(f'Игрок {self.owner.energy}')
            cell.controller.error_blink(context)

class Shift(GameMove):
    owner: Player
    
    def __init__(self, owner: Player, cell_out: CellVar, cell_in: CellVar, force=False):
        super().__init__(owner)
        self.cell_out_var = cell_out
        self.cell_in_var = cell_in
        self.force = force

    def turn_data(self, context):
        return self.cell_out_var.get(context), self.cell_in_var.get(context)
    
    def process(self, target: GameState):
        context = self.get_context(target)
        log = not context.rule.IS_SIMULATION
        # log = True # HACK
        if context.game.phase() != GamePhase.WATING:
            if log:
                tcg_log.debug('Была попытка походить в неправильную фазу')
            return 
        
        if not self.force and (context.players.current() != self.owner):
            if log:
                tcg_log.debug('Сейчас не очередь этого игрока')
            return 
        
        cell_out = self.cell_out_var.get(context)
        cell_in = self.cell_in_var.get(context)
        if cell_out is None:
            if log:
                tcg_log.debug('Клекта отсутствует на доске')
            return

        if cell_in is None:
            if log:
                tcg_log.debug('Клекта отсутствует на доске')
            return
        
        if cell_out.controller.can_shift(context, self.owner, cell_in):
            if log:
                tcg_log.info('Игрок может походить в эту клетку, воспроизводиться ход')
            cell_out.controller.shift(context, cell_in)
            self.turn(target)
            context.game.state.switch_state(GameStateReaction)
            if log:
                tcg_log.debug('СОСТОЯНИЕ ДОСКИ ДО РЕАКЦИИ'+context.board.debug_cells())
            self.done = True
        else:
            if log:
                tcg_log.debug(f'Клетка {cell_out} SHIFT TO Клетка {cell_in}')
            if log:
                tcg_log.debug(f'Игрок {self.owner.energy}')
            cell_in.controller.error_blink(context)
            cell_out.controller.error_blink(context)

class GuiInterface(Action):
    """Действия пользователя"""

class Hover(GuiInterface):
    owner: Player
    
    def __init__(self, owner: Player, x: float, y: float):
        super().__init__(owner)
        self.cell_var = CellPosition(
            row=int(y // 64),
            col=int(x // 64)
        )
    
    def process(self, target: GameState):
        context = self.get_context(target)
        if context.game.phase() in (
                GamePhase.DEFAULT,
                GamePhase.BUILD,
                GamePhase.READY,                
                ):
            # tcg_log.debug('В данную фазу наведение не работает')
            return 
        
        cell = self.cell_var.get(context)
        if cell is None:
            # tcg_log.debug('Клекта отсутствует на доске')
            path = f'selected_cell'
            prev = context.storage.get(path)
            if prev is not None:
                animation, visual, index = prev
                animation.reverse = True
                context.storage[path] = None
            return
        
        # tcg_log.debug('подсветка клетки')
        cell.controller.hover(context, self.owner)
        self.done = True
        
class Command(Action):
    """Команда из вне"""

class Interrupt(Command):
    def process(self, target: GameState):
        context = self.get_context(target)
        if context.game.phase() != GamePhase.REACTION:
            tcg_log.debug('Данную фазу нельзя прервать')
            return
        
        target.interruption = True
        tcg_log.info('Реакция была принудительно прервана')
        self.done = True
        
class EditBoard(Command):
    def __init__(self, owner: Player, force=False):
        super().__init__(owner)
        self.force = force
    
    def process(self, target: GameState):
        context = self.get_context(target)
        if context.game.phase() == GamePhase.EDIT:
            tcg_log.debug('Вы уже находитесь в режиме редактирования')
            return
        
        if context.game.phase() == GamePhase.REACTION:
            if self.force:
                context.game.action(Interrupt(self.owner))
                target.update(float('inf')) # HACK
            else:
                tcg_log.debug('В данную фазу нельзя переключиться в режим редактирование, можно вызвать прерывание')
                return
        
        prev_state = type(context.game.state)
        context.game.state.switch_state(GameStateEdit)
        context.game.state.prev_state = prev_state
        tcg_log.info('Было произведено переключение в режим редактирования')
        self.done = True
        
class ResumGame(Command):
    def process(self, target: GameState):
        context = self.get_context(target)
        if context.game.phase() != GamePhase.EDIT:
            tcg_log.debug('невозможно выполнить опирацию "возобновить"')
            return

        context.game.state.switch_state(context.game.state.prev_state)
        context.board.buffer.compress()
        tcg_log.info('Было произведено переключение в режим до редактирования')
        self.done = True

class Restart(Command):
    def process(self, target):
        context = self.get_context(target)
        context.game.action(Interrupt(self.owner))
        context.game.history.records

class LoadCommand(Command):
    def unpack(self, value):
        if isinstance(value, DumpCommand):
            return value.unpack()
        return value
    
class DumpCommand(Command):
    def unpack(self):
        return 

class LoadPosition(LoadCommand):
    def __init__(self, owner, position):
        super().__init__(owner)
        self.position = self.unpack(position)

    def process(self, target):
        context = self.get_context(target)
        for cell, state in zip(context.board.buffer, self.position):
            owner, power = state
            cell.controller.load_energy(context, owner, power)

class DumpPosition(DumpCommand):
    def unpack(self):
        return self.position
        
    def process(self, target):
        context = self.get_context(target)
        self.position = [cell.controller.dump_energy(context) for cell in context.board.buffer]
            
class LoadTurn(LoadCommand):
    def __init__(self, owner, players):
        super().__init__(owner)
        self.players = self.unpack(players)

    def process(self, target):
        context = self.get_context(target)
        context.players.load(self.players)
        
class DumpTurn(DumpCommand):
    def unpack(self):
        return self.players
    
    def process(self, target):
        context = self.get_context(target)
        self.players = context.players.dump()
        
class LoadRule(LoadCommand):
    def __init__(self, owner, rules):
        super().__init__(owner)
        self.rules = self.unpack(rules)

    def process(self, target):
        context = self.get_context(target)
        context.rule.load(self.rules)

class DumpRule(DumpCommand):
    def unpack(self):
        return self.rules
    
    def process(self, target):
        context = self.get_context(target)
        self.rules = context.rule.dump()
        
class LoadState(LoadCommand):
    def __init__(self, owner,
                 state=None,
                 rules=None,
                 position=None,
                 players=None,
                 ):
        super().__init__(owner)
        state = self.unpack(state) or [None]*3
        self.rules = self.unpack(rules) or state[0]
        self.position = self.unpack(position) or state[1]
        self.players = self.unpack(players) or state[2]

    def process(self, target):
        context = self.get_context(target)
        if self.rules is not None:
            context.game.action(LoadRule(self.owner, self.rules))
        if self.position is not None:
            context.game.action(LoadPosition(self.owner, self.position))
        if self.players is not None:
            context.game.action(LoadTurn(self.owner, self.players))
            
class DumpState(DumpCommand):
    ALL = [True]*3
    
    def __init__(self, owner,
                 state=None,
                 rules=None,
                 position=None,
                 players=None,
                 ):
        super().__init__(owner)
        state = state or [None]*3
        self.rules = rules or state[0]
        self.position = position or state[1]
        self.players = players or state[2]
    
    def unpack(self):
        return (
            self.rules,
            self.position,
            self.players
        )
    
    def process(self, target):
        context = self.get_context(target)
        if self.rules is not None:
            req = DumpRule(self.owner)
            context.game.action(req)
            self.rules = req.rules
        if self.position is not None:
            req = DumpPosition(self.owner)
            context.game.action(req)
            self.position = req.position
        if self.players is not None:
            req = DumpTurn(self.owner)
            context.game.action(req)
            self.players = req.players

from tcg.history import History, Start as _Start, AwateTurn, Turn, Trace, Position

class Restart(Command):
    def process(self, target):
        super().process(target)
        context = self.get_context(target)
        history = context.history

        self.history = history.finish()
        context.players.restart()


class Start(Command):
    def process(self, target):
        super().process(target)
        context = self.get_context(target)
        history = context.history

        if not context.players.start():
            tcg_log.debug("Невозмножно начать игру!")
            return
        
        history.write(_Start(
            context.board,
            context.players,
            context.rule
        ))

        context.game.state.switch_state(GameStateWating)
        history.write(AwateTurn(context.players.current().game_id))



