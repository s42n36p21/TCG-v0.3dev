from typing import TYPE_CHECKING
from core.scene import Scene, CoroutineAdapter
if TYPE_CHECKING:
    from game.App import App
from game.gui_styles import style
from pathlib import Path
from game.settings import *
from pyglet import resource

class BootScene(Scene):
    master: 'App'
    
    def setup(self):
        self.setup_ui()
        self.coroutine(self.boot_resources)
        self.coroutine(self.boot_start_menu)
        self.coroutine(self.boot_utils)
        self.coroutine(self.boot_hotkeys)
        
    def boot_resources(self):
        from core.graphics import ResourcePool, Material, DEFAULT_SHDER_PROGRAM 
        material = dict()
        pool = ResourcePool()
        array = pool.new_array(1024, 1024)

        material_name = [
            # 'metal',
            'metal_1',
            'wood',
            # 'brick',
            # 'grass'
        ]

        for mat in material_name:
            material[mat] = Material.auto_load_material(
                'graphics/', mat, 'png',
                 1024, pool, array)
            yield

        DEFAULT_SHDER_PROGRAM['sunColor'] = 0.9, 0.9, 0.9
        DEFAULT_SHDER_PROGRAM['sunDirection'] = 0.5, 0.5, 1.0
        DEFAULT_SHDER_PROGRAM['ambientStrength'] = 0.2
        yield
    
    def boot_start_menu(self):
        from game.scene.main_menu_scene import MenuScene
        yield

    def boot_utils(self):
        from core.tile_world import TileWorld
        grid_world = TileWorld(64, 8)
        yield 1
        from pyglet.window import FPSDisplay
        fps = FPSDisplay(self.master, DEBUG_MENU_FONT_COLOR)
        yield 2
        from core.Camera import Camera
        camera = Camera(self.master)
        camera.zoom_to(2)
        yield 3
        from game.MainBackground import MainBackground
        texture = resource.texture('graphics/dbg1test.png')
        # bg = MainBackground(texture, self.batch)
        yield 4
        from game.actor import Player
        player_actor = Player(img='graphics/actor.png')
        yield 5
    
    def boot_hotkeys(self):
        yield

    def setup_ui(self):
        PATH = Path(__file__).parent.parent.parent.parent.absolute() / 'assets/gui_scene/boot.xml'
        from gui.ui_scene import Root
        from gui.parser import SceneConstructor

        root = Root(
                *self.master.size,
                style,
                self.master.batch_manager.create(10)
            )
        SceneConstructor(root).load(str(PATH))
        root.render()
        self.add(root)
