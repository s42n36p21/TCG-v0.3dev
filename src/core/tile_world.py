from typing import NamedTuple
from .Rect import Rect

class WorldSizeParametrs(NamedTuple):
    tile: float
    chunk: float

class Tile(NamedTuple):
    row: int
    col: int

    def position(self, size):
        return (self.col * size,
                self.row * size)
    
    def center(self, size):
        x, y = self.position(size)
        mid = size / 2
        return (x + mid, 
                y + mid)

class TileWorld:
    def __init__(self, tile_size=64, chunk_size=8):
        self.size = WorldSizeParametrs(tile_size, chunk_size)

    def point_to_chunk(self, x, y):
        return Tile(
            row=y // (self.size.chunk * self.size.tile),
            col=x // (self.size.chunk * self.size.tile)
        )
    
    def point_to_tile(self, x, y):
        return Tile(
            row=y // self.size.tile,
            col=x // self.size.tile
        )

    def point_to_rect(self, x, y):
        tile = self.point_to_tile(x, y)
        return Rect.from_pos_size(
            position=tile.position(self.size.tile),
            size=[self.size.tile]*2
        )

