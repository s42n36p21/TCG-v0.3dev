class IComponentWithContext:
    """Все объекты, связаные между собой через контекст"""
    context: 'Context'

class Context:
    game: 'Game'
    board: 'Board'
    players: 'PlayersManager'
    rule: 'Rules'
    history: 'History'
    animator: 'Animator'
    storage: dict
    
    def __init__(self):
        self.storage = dict()

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from tcg.board import Board
    from tcg.game import Game
    from tcg.players import PlayersManager
    from tcg.rule import Rules
    from core.Animator import Animator
    from tcg.history import History