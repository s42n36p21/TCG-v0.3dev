from pyglet.window import Window
from pyglet.clock import schedule_interval
from typing import Dict, Any
from .tools.logger import core_log, get_exception_msg

class App(Window):
    def __init__(self, **configs: Dict[str, Any]):        
        core_log.info("Запуск приложения")

        core_log.debug("Создание окна")
        super().__init__(**configs['window'])
        self.TPS = configs.get('tps', 120)

        core_log.debug("Начало загрузки главного компонента приложения")
        try:
            self.setup()
            core_log.debug("Зарузка главного компонента приложения завершена")
        except Exception as er:
            mr, tr = get_exception_msg(er)
            core_log.critical(f'Критическая ошибка """{mr}"""')
            core_log.debug(tr)
            core_log.info("Запуск приложения неуспешный. Сообщите об ошибке разработчику из логов")
            return
        else:
            core_log.debug(f"Запуск главного цикла обновления с TPS={self.TPS}")
            schedule_interval(self.loop, 1 / self.TPS)

            core_log.info("Успешный запуск приложения")
    
    def on_draw(self):
        self.clear()

    def setup(self):
        pass

    def loop(self, dt: float):
        pass

