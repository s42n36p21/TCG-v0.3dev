from pathlib import Path

class Settings:
    sound_effects = True
    chain_reaction = True
    fullscreen = False
    sensor_type = 0

    def load(self):
        pass
    def save(self):
        pass

ASSET_DIR = Path(__file__).parent.parent.parent.resolve() / "assets" / "graphics"