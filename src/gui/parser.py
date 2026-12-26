import xml.etree.ElementTree as ET
from gui.widget import (
    BaseWidget,
    Panel,
    Text,
    Button,
    TextCtrl,
    Slider,
    CheckBox,
    Space,
    ProgressBar
)

widget = (
    BaseWidget,
    Panel,
    Text,
    Button,
    TextCtrl,
    Slider,
    CheckBox,
    Space,
    ProgressBar
)

class WidgetFactory:
    def __init__(self, widgets):
        self.widgets = widgets
    
    def create(self, widget_type, parent, widget_class, widget_id, styles):
        for widget in self.widgets:
            if widget.TAG == widget_type:
                print(f'Создаем {widget.TAG}')
                return widget(parent, widget_class, widget_id, **styles)
        print(f'Создаем EMPTY')
        return BaseWidget(parent, widget_class, widget_id, **styles)
    
    def default_text(self, parent, text: str):
        print(f'Создаем текст {text}')
        return Text(parent, text=text)

DEFAULT_WIDGET = WidgetFactory(widget)

class SceneConstructor:
    def __init__(self, root):
        self.root = root
    
    def load(self, path):
        root = self.load_from_xml(path)
        self.create_text(root.text.strip(), self.root)
        self.create_children(root, self.root)
        
    def load_from_xml(self, path):
        """Загружает описание меню из XML файла"""
        tree = ET.parse(path)
        return tree.getroot()

    def create_children(self, tree: ET.ElementTree, parent):
        for child in tree:
            self.create_widget(child, parent)
    
    def create_text(self, text: str, parent):
        if text:
            DEFAULT_WIDGET.default_text(parent, text)
    
    def create_widget(self, widget: ET.Element, parent):
        widget_type = widget.tag
        widget_attrs = widget.attrib
        widget_prev_text = widget.text.strip() if widget.text else ""
        widget_next_text = widget.tail.strip() if widget.tail else ""
        widget_class = widget.attrib.get('class')
        widget_id = widget.attrib.get('id')
        styles = widget.attrib
        for wrong_atrrib in ['class', 'id']:
            if wrong_atrrib in styles:
                del styles[wrong_atrrib]

        print({
            'parent': type(parent),
            'widget_type': widget_type,
            'widget_attrs': widget_attrs,
            'widget_prev_text': widget_prev_text,
            'widget_next_text': widget_next_text,
            'widget_class': widget_class,
            'widget_id': widget_id,
            'styles': styles,
               })
        
        element = DEFAULT_WIDGET.create(widget_type, parent, widget_class, widget_id, styles)
        self.create_text(widget_prev_text, element)
        self.create_children(widget, element)
        self.create_text(widget_next_text, parent)