# import pyglet

# pyglet.options['debug_graphics_batch'] = True
from pathlib import Path
assets_path = str(Path(__file__).resolve().parent.parent / 'assets')
from pyglet import resource
resource.path.append(assets_path)

from testroom import Game
from pyglet.app import run
from pyglet.gl import Config
from pyglet import clock
from game.App import App

# class Game(App):
#     pass

config = Config( 
    stencil_size = 8,
    depth_size = 24,
    double_buffer = True,
    sample_buffers = 0,
    vsync = False 
)

def main():
    game = Game(
            window = dict(
                caption="The Cells game",
                resizable=True,
                config=config,
                fullscreen=False
                ),
    
            tps=120
            )   
    
    run(interval=1/120)

# def main():
#     import tcg.editor 
    
    
if __name__ == "__main__":
    main()
    