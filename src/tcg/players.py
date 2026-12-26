from tcg.energy import Energy
from enum import Enum, auto
from collections import deque
from tcg.context import IComponentWithContext


class PlayerState:
    SPECTATOR = auto()
    NOT_READY = auto()
    READY = auto()
    IN_GAME = auto()
    DROPPED = auto()

class Player:
    """Игрок tcg"""
    energy: Energy = None
    immunity: int = None
    state: PlayerState
    game_id: int
    team: int = None
    
    def __init__(self, game_id):
        self.game_id = self.team = game_id
        self.state = PlayerState.NOT_READY
    
    def __repr__(self):
        return f'Player='+str(self.game_id)+'+'+str(self.immunity)
    
    def __eq__(self, value):
        return self.game_id == value.game_id

    def kick(self):
        if self.state == PlayerState.IN_GAME:
            self.state = PlayerState.DROPPED
            
    def restart(self):
        if self.is_active():
            self.state = PlayerState.NOT_READY
    
    def start(self):
        if self.is_active():
            self.state = PlayerState.IN_GAME
            self.immunity = 1
    
    def is_ready(self):
        return self.state == PlayerState.READY
    
    def is_active(self):
        return self.state != PlayerState.SPECTATOR
    
    def ready(self):
        if self.state == PlayerState.NOT_READY:
            self.state = PlayerState.READY
             
    def unready(self):
        if self.state == PlayerState.READY:
            self.state = PlayerState.NOT_READY
    
    def spectate(self):
        self.state = PlayerState.SPECTATOR
        
    def copy(self):
        p = Player(self.game_id)
        p.energy = self.energy
        p.immunity = self.immunity
        p.state = self.state
        p.team = self.team
        return p
        
class PlayersManager(IComponentWithContext):
    """Управление игроками"""
    
    players: dict[int, Player]
    
    def __init__(self, context):
        self.context = context
        self.players = dict()
        self.queue: deque[int] = deque()

    def join(self, player: Player):
        """Вступить игроку"""
        self.players[player.game_id] = player

    def leave(self, player: Player):
        """Покинуть игру"""
        del self.players[player.game_id]
        self.queue.remove(player.game_id)

    def restart(self):
        """Новая игра"""
        self.queue.clear()
        for i, p in self.players.items():
            p.restart()
        
    def check_ready(self):
        return all([
            p.is_ready()
            for i, p in self.players.items()
            if p.is_active()
        ])
    
    def check_alive_and_remove(self, owners: dict[Energy, int]):
        if self.context.rule.UNDYING_MODE:
            return
        for game_id in list(self.queue):
            player = self.players.get(game_id)
            if player is None:
                continue
            
            if player.energy in owners:
                continue
            
            from tcg.history import Lose
            if not player.immunity:
                self.context.history.write(
                    Lose(player.game_id)
                )
                self.queue.remove(game_id)
    
    def start(self):
        """Начать игру"""
        if not self.check_ready():
            return
        for i, p in self.players.items():
            p.start()
            self.queue.append(i)
        return True
        
    def kick(self, player: Player):
        """Выгнать игрока из игры"""
        try:
            player.kick()
            self.queue.remove(player.game_id)
        except ValueError:
            pass
        
    def check_gameover(self):
        """Проверка что игра окончена"""
        return len({self.players.get(p).team for p in self.queue}) <= 1

    def get_winers(self):
        """Получить победителей игры"""
        return [self.players.get(p) for p in self.queue]

    def low_immunity(self, player_id: int):
        player = self.players.get(player_id)
        if player is not None:
            player.immunity = max(0, player.immunity-1)
        
    def next(self):
        self.low_immunity(self.queue[0])            
        self.queue.rotate(-1)
    
    def set_current(self, player: Player):
        lim = len(self.queue)
        k = 0
        while lim > k:
            k += 1
            self.queue.rotate(1)
            if self.players.get(self.queue[0]) == player:
                print("Нашли!!!")
                return

    def back(self):
        self.queue.rotate(1)
    
    def current(self):
        return self.players.get(self.queue[0])
    
    def load(self, state):
        players, queue = state
        self.players, self.queue = {i: p.copy() for i, p in players.items()}, queue.copy()
        return self
    
    def dump(self):
        queue = self.queue.copy()
        # print(f'оригинал:{self.queue} копия:{queue}') # DEBUG
        return (
            {i: p.copy() for i, p in self.players.items()},
            self.queue.copy()
        )
    