from traceback import format_exc, extract_tb
from sys import exc_info
import logging
from logging.handlers import RotatingFileHandler
import colorama
from colorama import Fore, Back, Style
from typing import Dict, Optional

colorama.init(autoreset=True)

class ColoredFormatter(logging.Formatter):
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Style.BRIGHT
    }
    name_colors = dict()
    
    def __init__(self, fmt=None, datefmt=None, style='%'):
        super().__init__(fmt, datefmt, style)
    
    @classmethod
    def add_name_color(cls, name, color):
        cls.name_colors[name] = color
    
    def format(self, record):
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = self.COLORS[levelname] + levelname + Style.RESET_ALL
        
        if record.name in self.name_colors:
            name = record.name
            record.name = self.name_colors[record.name] + name + Style.RESET_ALL
        
        result = super().format(record)
        
        record.levelname = levelname
        if record.name in self.name_colors:
            record.name = name
        return result

file_handler = RotatingFileHandler('app.log', maxBytes=1048576, backupCount=5)
file_handler.setLevel(logging.DEBUG)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)

file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(file_formatter)

console_formatter = ColoredFormatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(console_formatter)

def get_exception_msg(er):
    exc_type, exc_value, exc_traceback = exc_info()
    
    frame = extract_tb(exc_traceback)[-1]
    filename = frame.filename
    line_number = frame.lineno
    function_name = frame.name
    
    return (f'''
        Error: {type(er).__name__}: {er};
        File: {filename};
        Row: {line_number};
        Function: {function_name};''',
           f'Traceback:\n{format_exc()};')

def get_logger(name: str, lvl=logging.DEBUG, handlers: str='fc', name_color=Fore.MAGENTA):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    console_formatter.add_name_color(name, name_color)

    if 'f' in handlers:
        logger.addHandler(file_handler)
    if 'c' in handlers:
        logger.addHandler(console_handler)
    
    return logger

core_log = get_logger('CORE', name_color=Fore.YELLOW)
tcg_log = get_logger('TCG', name_color=Fore.MAGENTA)
game_log = get_logger('GAME', name_color=Fore.GREEN)