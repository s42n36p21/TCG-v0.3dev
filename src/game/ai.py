from tcg.players import Player, PlayersManager 
from game.actor import MoveableActor
from random import shuffle, randint, choice
from tcg.game import Game
from tcg.simulator import Simulation
from tcg.action import LoadState, DumpState, Hit
from tcg.assembler import CellPosition
from tcg.game import GamePhase, GameStateWating
from time import time

class Bot:
    """Эмитация игрока"""
    actor: 'MoveableActor'
    ai: 'AI'
    
    def __init__(self, actor: 'MoveableActor', ai: 'AI', player:'Player'=None):
        self.actor = actor
        self.ai = ai
        self.player = player
        self.best_move = None
        self.thinking = False
        self.wate_time = float('inf')
        self.thinking = 0.5
        self.crazy_move = 5
        self.cheat_sheet = [[[-1,-1],[1,-1],[-1,1],[1,1]],[[0,0]]]
        self.cheat_sheet = [[[1,0]]]
        self.cheat_sheet = [[[0,0]]]
        
        self.cheat_sheet = None 
    
    def think(self, dt):
        self.thinking -= dt
        if self.thinking < 0: 
            self.thinking = randint(1, 25) * 0.1
            return True
    
    def thinking_show(self):
        path, val = self.ai.evaluation
        print(round(time() - self.ai.start_time, 2),":",' -> '.join([
            '-'.join(node)
            for node in path 
        ]), '|', round(val, 3))
    
    def get_move(self):
        player = self.ai.vision.game.context.players.current()
        
        if self.cheat_sheet:
            return Hit(player, CellPosition(*choice(self.cheat_sheet.pop(0))))
        # return self.ai.get_move(player, 100)
        
        if self.crazy_move > 0:
            return self.ai.get_move(player, 3+(5-self.crazy_move))
        return self.ai.get_move(player, 8)
    
    def update(self, dt):
        self.actor.update(dt)
        self.actor.update_effect(dt)
        if (self.ai.vision.game.phase() != GamePhase.WATING):
            return
        self.wate_time -= dt
        if self.wate_time > 0:
            return
        
        if self.best_move is None:
            if (self.player is None) or(self.player == self.ai.vision.game.context.players.current()):
                best_move = self.get_move()
                if best_move is None:
                    if self.actor.target is None:
                        if self.think(dt):
                            self.goto_cell(randint(-2, 2), randint(-2, 2))
                            self.thinking_show()
                    return
                self.best_move = CellPosition(*best_move.cell_var.get(self.ai.vision.sim.context).model.position)
                self.goto_cell(self.best_move.row, self.best_move.col)
        elif self.reached():
            self.crazy_move -= 1
            self.actor.stop()
            self.ai.vision.game.action(Hit(self.ai.vision.game.context.players.current(), self.best_move))
            self.best_move = None
            self.wate_time = 0.5
    
    def goto_cell(self, row, col): 
        x, y = col * 64 + 32, row * 64 + 32
        self.actor.goto(x, y)
    
    def reached(self):
        row, col = row, col = self.best_move.row, self.best_move.col
        x, y = col * 64 + 32, row * 64 + 32
        tx, ty = self.actor.position
        return (abs(tx-x) < 32) and (abs(ty-y) < 32)
            
    
class TERMINAL_STATE:
    WIN = 1
    DRAW = 0
    LOSE = -1    
    UNKNOW = None

class PLAYER_TARGET:
    MAX = 1
    MIN = 0

class AI:
    """Мозги бота"""
    def __init__(self, vision: 'Vision'):
        self.vision = vision
        self.start_time = 0
        self.search = None
        self.answer = None
    
    def search_move(self, player: 'Player'=None, depth=50):
        yield
        print('ИЩЕМ ХОД')
        self.start_time = time()
        self.vision.set_me(player)
        
        position = self.vision.get_position()
        # for cell in self.vision.sim.context.board.buffer: # HACK
        #     cell.view.update()
        print(position.players)
            
        best_move = None
        best_value = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        
        for action in self.vision.get_actions(position):
            row, col = action.cell_var.get(None).position
            self.thinking_path.append((str(row+2), str(col+2)))
            new_position = self.vision.get_result(position, action)
            yield from self.minimax(new_position, depth-1, alpha, beta, PLAYER_TARGET.MIN)
            move_value = self.answer
            
            if move_value > best_value:
                best_value = move_value
                best_move = action
            
            self.thinking_path.pop()
            if not move_value:
                continue
            alpha = max(alpha, move_value)
            if beta <= alpha:
                break
        print('НАШЛИ', best_move.cell_var)
        print(f'время поиска: {round(time()-self.start_time, 2)} секунд')
        print(f'Оценка позиции: {best_value}')
        self.answer = best_move
        yield
    
    def get_move(self, player: 'Player'=None, depth=50):
        if self.search is not None:
            start = time()
            while (time() - start) < 0.005:
                try:
                    for _ in range(10):
                        next(self.search)
                except StopIteration:
                    self.search = None
                    return self.answer
            return
        self.thinking_path = []
        self.evaluation = [], 0
        self.answer = None
        self.search = self.search_move(player, depth)
        
    def get_player_target(self, player: Player):
        return PLAYER_TARGET.MAX if self.player == player else PLAYER_TARGET.MIN
    
    def thinking_show(self, calc=False):
        # return
        if calc:
            self.evaluation = self.thinking_path.copy(), self.answer or 0
        path, val = self.evaluation
        print(round(time() - self.start_time, 2),":",' -> '.join([
            '-'.join(node)
            for node in path 
        ]), '|', round(val, 3))
    
    def minimax(self, position: 'Position', depth: int, alpha: int, beta: int, player):
        self.thinking_show(True)
        if (depth <= 0) or self.vision.is_terminal_state(position):
            if depth <= 0:
                print('Не хватает глубины')
            self.answer = self.vision.evaluate(position, depth, player)
            self.evaluation = self.thinking_path.copy(), self.answer
            self.thinking_show()
            yield
            
        elif player == PLAYER_TARGET.MAX:
            val = float('-inf')
            for action in self.vision.get_actions(position):
                row, col = action.cell_var.get(None).position
                self.thinking_path.append((str(row+2), str(col+2)))
                new_position = self.vision.get_result(position, action)
                yield from self.minimax(new_position, depth-1, alpha, beta, PLAYER_TARGET.MIN)
                evaluation = self.answer
                val = max(val, evaluation)
                self.thinking_path.pop()
                if not evaluation:
                    continue
                alpha = max(alpha, evaluation)
                if beta <= alpha:
                    break
            self.answer = val
            yield
        else:
            val = float('inf')
            for action in self.vision.get_actions(position):
                row, col = action.cell_var.get(None).position
                self.thinking_path.append((str(row+2), str(col+2)))
                new_position = self.vision.get_result(position, action)
                yield from self.minimax(new_position, depth-1, alpha, beta, PLAYER_TARGET.MAX)
                evaluation = self.answer
                val = min(val, evaluation)
                self.thinking_path.pop()
                if not evaluation:
                    continue
                beta = min(beta, evaluation)
                if beta <= alpha:
                    break
            self.answer = val
            yield
        
class Vision:
    """Зрение бота"""
    def __init__(self, game: 'Game'):
        self.game = game
        self.sim = Simulation(self.game)
        self.me: Player = None
    
    def debug_state(self):
        return
        req = DumpState(self, DumpState.ALL)
        self.sim.action(req)
        
        print()
        mat = [[1,1,1],
                [1,1,1],
                [1,1,1]]
        for state, cell in zip(req.position, self.sim.context.board.buffer):
            row, col = cell.position
            mat[row-3+1][col+1] = state
        print(*mat, sep='\n')
        print(self.sim.context.players.queue)
    
    def is_terminal_state(self, position):
        self.sim.action(LoadState(self, position))
        self.debug_state()
        return self.sim.context.players.check_gameover()
    
    def get_actions(self, position):
        """Все возможные ходы"""
        self.sim.action(LoadState(self, position))
        player = self.sim.context.players.current()
        actions = [Hit(player, cell)
                for cell in self.sim.context.board.buffer
                if cell.controller.can_hit(
                    self.sim.context, player
                )]
        shuffle(actions)
        return actions
    
    def get_result(self, position, action):
        """Берёт состояние и действие и отдает результат"""
        self.sim.action(LoadState(self, position))
        # print("ДО ДЕЙСТВИЯ")
        # self.debug_state()
        self.sim.action(action)
        self.sim.simulate()
        req = DumpState(self, DumpState.ALL)
        self.sim.action(req)
        # print("ПОСЛЕ ДЕЙСТВИЯ")
        # self.sim.action(LoadState(self, req))
        # self.debug_state()
        return req
    
    def set_me(self, me):
        self.me = me
    
    def evaluate(self, position, depth, player):
        depth += 2
        sing = -1 if (player != PLAYER_TARGET.MAX) else 1 
        if self.is_terminal_state(position) and self.me:
            self.sim.state.switch_state(GameStateWating)
            if any([p == self.me for p in self.sim.context.players.get_winers()]):
                return TERMINAL_STATE.WIN - 1/depth
            return TERMINAL_STATE.LOSE + 1/depth
        else:
            self.sim.state.switch_state(GameStateWating)
            return TERMINAL_STATE.DRAW + 1/depth * sing * 0.5
        
        
    def get_position(self):
        self.sim.sync_game()
        req = DumpState(self, DumpState.ALL)
        self.sim.action(req)
        return req
    
class Position:
    """Позиция в игре"""
    state: int
    turn: Player
    score: TERMINAL_STATE
    cost: int

class GameTreeNode:
    pass

class GameTree:
    pass

