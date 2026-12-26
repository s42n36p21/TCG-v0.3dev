from tcg.assembler import Assembler, Board, Cell, CellVar
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Type, List
from functools import wraps

class Command(ABC):
    """Комады для удобного редактирования игрового поля"""
    
    def __init__(self, assembler: Assembler, *args, **kwargs):
        self.assembler = assembler
        self._args = args
        self.kwargs = kwargs
    
    @abstractmethod
    def execute(self):
        """Исполнить команду, Если вереёт True, значит нельзя выполнить"""
    
    def undo(self):
        """Выпонить отмену команды (откат). Если вернёт True, значит откат невозможен"""
        return True
    
    def redo(self):
        """Повторить команду, при условии что она до этого была выполнена и отменена. По умолчанию просто повторяет execute"""
        self.execute()
        
class ProxyCommand(Command):
    _command: Command
    
    def execute(self):
        return self._command.execute()
    
    def undo(self):
        return self._command.undo()
    
    def redo(self):
        return self._command.redo()
    
    
class MultiCommand(Command):
    """Выполняет за один такт и одно дейтсвие несколько команд"""
        
    def __init__(self, assembler, *args: Command, **kwargs):
        super().__init__(assembler, *args, **kwargs)
    
    def execute(self):
        for cmd in self._args:
            cmd: Command
            cmd.execute()
            
    def undo(self):
        for cmd in reversed(self._args):
            cmd: Command
            cmd.undo()
            
    def redo(self):
        for cmd in self._args:
            cmd: Command
            cmd.redo()
    
class CreateCellCommand(Command):
    def __init__(self, assembler: Assembler, row: int, col: int, cell_type: Type[Cell]):
        super().__init__(assembler, row, col, cell_type)    

    def execute(self):
        self.created_cell = self.assembler.create(*self._args)
        self.created_cell.view.render()
    
    def undo(self):
        self.assembler.delete(self.created_cell)
        self.created_cell.delete()

class DeleteCellCommand(Command):
    def __init__(self, assembler, cell: Cell):
        super().__init__(assembler)
        self.cell = cell
    
    def execute(self):
        self.assembler.delete(self.cell)
        self.cell.delete()
    
    def undo(self):
        row, col, index = *self.cell.position, self.cell.index
        board = self.assembler.board
        board.buffer.put(self.cell, index)
        board.map.add(row, col, self.cell)
        self.assembler.SIB.pop()
        self.cell.view.render()

class ModifyCellCommand(Command):
    def __init__(self, assembler, cell: Cell, code, value):
        super().__init__(assembler)
        self.cell = cell
        self.code = code
        self.value = value
    
    def execute(self):
        self.prev_mod = self.cell.model.modifier.prop.copy()
        self.assembler.update(self.cell, self.code, self.value)
        self.cell.view.delete()
        self.cell.view.render()
    
    def undo(self):
        self.assembler.update(self.cell, 5, self.prev_mod.copy())
        self.cell.view.delete()
        self.cell.view.render()

class LinkCellCommand(Command):
    def __init__(self, assembler, out_cell: Cell, inc_cell: Cell):
        super().__init__(assembler)
        self.out_cell = out_cell
        self.inc_cell = inc_cell
        
    def execute(self):
        self.assembler.link(self.out_cell, self.inc_cell)
        self.inc_cell.view.render_sides()
        self.out_cell.view.render_sides()
    
    def undo(self):
        self.assembler.unlink(self.out_cell, self.inc_cell)
        self.inc_cell.view.render_sides()
        self.out_cell.view.render_sides()
        
class UnlinkCellCommand(Command):
    def __init__(self, assembler, out_cell: Cell, inc_cell: Cell):
        super().__init__(assembler)
        self.out_cell = out_cell
        self.inc_cell = inc_cell
        
    def execute(self):
        self.assembler.unlink(self.out_cell, self.inc_cell)
        self.inc_cell.view.render_sides()
        self.out_cell.view.render_sides()
    
    def undo(self):
        self.assembler.link(self.out_cell, self.inc_cell)
        self.inc_cell.view.render_sides()
        self.out_cell.view.render_sides()

class ClearLinksCellCommand(ProxyCommand):
    def __init__(self, assembler, cell: Cell):
        super().__init__(assembler)
        
        commands = []
        for inc_cell in cell.model.links.outgoing_links:
            commands.append(
                UnlinkCellCommand(self.assembler, cell, inc_cell)
            )
        for out_cell in cell.model.links.incoming_links:
            commands.append(
                UnlinkCellCommand(self.assembler, out_cell, cell)
            )
        self._command = MultiCommand(self.assembler, *commands)
    
class Tool:
    editor: 'Editor'
    CELL_TYPE = [Cell]

    def __init__(self, editor):
        self.editor = editor

    def create(self, row, col, cell_type=0):
        self.editor.execute(CreateCellCommand, row, col, self.CELL_TYPE[cell_type])

    def get_cell(self, exp: CellVar):
        return exp.get(self.editor.asm)

    def delete(self, exp):
        delete_cell = self.get_cell(exp)
        self.editor.execute(DeleteCellCommand, delete_cell)

    def link(self, out_cell, inc_cell):
        out, inc = self.get_cell(out_cell), self.get_cell(inc_cell)
        self.editor.execute(LinkCellCommand, out, inc)

    def unlink(self, out_cell, inc_cell):
        out, inc = self.get_cell(out_cell), self.get_cell(inc_cell)
        self.editor.execute(UnlinkCellCommand, out, inc)

    def clearlinks(self, exp):
        cell = self.get_cell(exp)
        self.editor.execute(ClearLinksCellCommand, cell)
    
    def safecreate(self, row, col, cell_type=0):
        if self.editor.board.map.select(row, col) is None:
            self.create(row, col, cell_type)

    def safedelete(self, exp):
        delete_cell = self.get_cell(exp)
        if delete_cell is None:
            print('Нихуя')
            return
        
        delete_cell.model.links._outgoing_links

        self.editor.execute(MultiCommand,
            self.editor.command(ClearLinksCellCommand, delete_cell),
            self.editor.command(DeleteCellCommand, delete_cell)
            )

    def modify(self, row, col, code, prop: str):
        cell = self.editor.board.map.select(row, col)
        if cell is None:
            return
        from tcg.cell import CellModifier
        if prop.isdigit():
            prop = CellModifier(int(prop))
        else:
            prop = getattr(CellModifier, prop)
        self.editor.execute(ModifyCellCommand, cell, code, prop)

from tcg.context import Context

class Editor:
    def __init__(self):
        self.board = Board()
        self.asm = Assembler(self.board)
        self.cmd_history: List[Command] = list()
        self.undo_history: List[Command] = list()
        self.tool = Tool(self)
        self.attached = True
        
    @staticmethod
    def when(_method=None, /,
             attached=True,
             ):
        
        def predicate(state, guard):
            return (guard is None) or (state == guard)
            
        def decorator(_method):    
            @wraps(_method)
            def wrapper(self, *args, **kwargs):
                if predicate(self.attached, attached):
                    return _method(self, *args, **kwargs)
                return
            return wrapper
        if callable(_method):
            return decorator(_method)
        return decorator
    
    
    def attach(self, context: Context):
        self.detach()
        self.board = context.board
        self.asm = Assembler(self.board)
        self.attached = True
        
    @when(attached=True)
    def detach(self):
        self.asm = None
        self.board = None
        self.attached = False
    
    @when(attached=True)
    def undo(self):
        if not self.cmd_history:
            return
        
        cmd = self.cmd_history.pop()
        if cmd.undo():
            self.cmd_history.clear()
        else:
            self.undo_history.append(cmd)
    
    @when(attached=True)
    def redo(self):
        if not self.undo_history:
            return
        
        cmd = self.undo_history.pop()
        cmd.redo()
        self.cmd_history.append(cmd)

    @when(attached=True)
    def execute(self, cmd: Command, *args, **kwargs):
        cmd = self.command(cmd, *args, **kwargs)
        cmd.execute()
        self.cmd_history.append(cmd)

    @when(attached=True)
    def command(self, cmd: Command, *args, **kwargs):
        return cmd(self.asm, *args, **kwargs)
    
    def delete(self):
        self.cmd_history.clear()
        self.undo_history.clear()