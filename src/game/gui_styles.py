from gui.style import StyleManager, Selector

style_dict = {
    '*': {
        'color': (250, 250, 250, 255),
        'font_size': 24,
        'font_name': 'Verdana',
        'root_font_size': 24,
    },
    
    '.btn': {
        'size': ('1fr', 'auto'),
        'justify': 'center',
        'align': 'center',
        'display': 'flex',
        'axis': False,
        # 'min_width': 100,
        # 'min_height': 100,
    },
    
    '.fit': {
        'size': 'fit fit'.split()
    },

    '.score-board': {
        'display': 'flex',
        'align': 'start',
        'justify': 'end',
        'size': 'fit fit'.split()  
    },

    'panel.sb-title': {
        'color': (15, 15, 15, 170),
        'display': 'flex',
        'duraction': 'row',
        'align': 'center',
        'justify': 'center',
        'size': '1fr fit'.split(),
        'padding': (1,),
        'margin': (0,),
        'min_width': 300
    },

    'panel.sb-string': {
        'color': (10, 10, 10, 130),
        'display': 'flex',
        'duraction': 'row',
        'align': 'center',
        'justify': 'between',
        'size': '1fr fit'.split()  ,
        'padding': (1,),
        'margin': (0,),
    },
    
    '.ae': {
        'align': 'end'  
    },
    
    '.je': {
        'justify': 'end'  
    },
    
    '.ac': {
        'align': 'center'  
    },
    
    '.jc': {
        'justify': 'center'  
    },

    '.row': {
        'display': 'flex',
        'duraction': 'row',
        # 'margin': (0,)
    },
    
    '.stretch': {
        'size': '1fr 1fr' 
    },

    '.gx': {
        'width': '1fr' 
    },

    '.rect': {
        'width': 100,
        'height': 100
    },
    
    '.gy': {
        'height': '1fr' 
    },

    '.center': {
        'justify': 'center',
        'align': 'center',
    },
    
    'panel': {
        'min_width': 10,
        'min_height': 10,
        'padding': (15,),
        'margin': (10,),
        'color': (10, 10, 10, 130),
    },
    
    'text': {
        'margin': (0, 0, 0, 0)
    },
    
    '.test': {
        'width': '1fr'
    },
    
    'text.hide':{
        'color': (250,250,250,255),
    },
    
    'text.btn': {
        'size': (400, 100),
        'padding': (0,),
        'margin': (0,),
    },
    
    'text.title': {
        'color': (250, 250, 250, 255),
        'weight': 'bold',
        # 'italic': True,
        'font_size': 32,
        'margin': (10,),
    },
    
    '.pad20': {
        'padding': (20,)
    },

    '.menu': {
        'justify': 'center',
        # 'align': 'center',
        # 'align': 'start',  
        'padding': (20,),
        'size': '100% 100%'.split()
    },
    
    'slider': {
        'width': '1fr',
        'min_width': '100px',
        'height': '10px',
        'margin': (0, 20,),
        'color': (70, 70, 70, 255),
        'value': 0.3
    },
    
    'check': {
        'size': (50, 50),
        'border': 7,
        'color': (250, 250, 250),
        'margin': (0, 20,),
        'value': True
    },
    
    '.html': {
        'display': 'flex',
        'justify': 'start',
        'align': 'start',
        'padding': (0,),
        'margin': (0,),
        'size': '100% 100%'.split()
    },
    
    'ctrl': {
        'font_name': 'consolas',
        'border': 3,
        'color': (200,200,200, 255),
        'width': '1fr',
        'min_width': '70px',
        'margin': (0, 20,),
        'text_align': 'center',
        'value': 'lorem'
    },
    
    'ctrl@caret': {
        'color': (250,250,250, 255)  
    },
    
    'ctrl@frame': {
        'color': (250, 130, 0)  
    },
    
    '.between': {
        'justify': 'between'
    },
    
    '.j-el': {
        'justify': 'evenly'
    },
    
    '.j-ar': {
        'justify': 'around'
    },
    
    'progress': {
        # 'width': 200,
        # 'height': '16px',  
        'color': (50, 250, 50,),
        # 'min_width': 100,
        # 'min_height': 20,
        'min_size': '200 20'.split()
    },
    
    'check@accent': {
        'color': (50, 250, 50)
    },
    
    '.big_pad': {
        'padding': (30,),
        'width': '1fr'
    },
    
    'button@content.big_pad': {
        'padding': (0,),
        'width': 0
    },
    
    'slider@thumb': {
        'color': (250, 250, 250, 255)
    },
    
    'button': {
        'color': (10, 10, 10, 130),
        'padding': (10,),
        'margin': (10,),
        'justify': 'center',
        'align': 'center',
        'display': 'flex'
    },
    
    'panel.debug': {
        'color': (250, 250, 250, 100)  
    },
    
    'button@content': {
        'color': (50, 250, 50, 255),
        'justify': 'center',
        'align': 'center',
    },
    
    'button.title': {
        'color': (0, 0, 0, 0),
        'margin': (10,),
        'width': '400' 
    },
    
    'text.title:hover': {
        'color': (0, 0, 0, 0),
        'margin': (10,),
        'width': '400' 
    },
    
    '.show': {
        'size': (100, 100),
        'color': (130,130,130,255)  
    },
    
    '.list': {
        'display': 'flex',
    },
    
    '.grid': {
        'display': 'grid',
        'size': ['1fr', '1fr'],
        'row_template': 'auto '*33,
        'column_template': 'auto auto auto',
    #     'grid_template_area': '''
    # menu first second 
    # 1 a1 b1 
    # 2 a2 b2
    # 3 a3 b3
    # '''
    },
    
    'space': {
        'size': ['1fr', '1fr'],
        'color': (200,200,0,00)  
    },
    
    '.hide': {
        'color': (0,0,0,0)
    },
    
    'button@content.red': {
        'color': (250, 50, 50, 255)
    },
    
    'button@content': {
        'min_width': 0,
        'min_height': 0,
    },
    
    'text.version': {
        'margin': (10,),
        'font_size': 16
    },
    
    'button@content.blue': {
        'color': (50, 50, 250, 255)
    },
    'button@content.yellow': {
        'color': (250, 250, 50, 255)
    },
    'button@content.lime': {
        'color': (50, 250, 50, 255)
    },
    
    '.bar': {
        'display': 'grid',
        'grid_template_area': '''
    . . w w . .
    . . w w . .
    a a s s d d
    a a s s d d
    l l l r r r
    l l l r r r
    p p p p p p
    p p p p p p
    ''',
    # 'grid_template_area': '''
    # w w w
    # . a .
    # . . .
    # ''',
    
    },
    
    '.w': {
        'area_name': 'w',
        # 'grid_column': (1, 3),
        # 'grid_row': (0,)
    },
    '.a': {
        'area_name': 'a'
    },
    '.s': {
        'area_name': 's'
    },
    '.d': {
        'area_name': 'd'
    },
    '.r': {
        'area_name': 'r'
    },
    '.l': {
        'area_name': 'l'
    },
    '.p': {
        'area_name': 'p'
    },

    '.history-table': {
        'display': 'flex',
        'duraction': 'row',
    },

    '.history-table-column': {
        'display': 'flex',
        'width': '1fr'
    },

    'button.history-table-cell': {
        'color': (10, 10, 10, 130),
        'padding': (5,15),
        'margin': (0,),
        'justify': 'center',
        'align': 'center',
        'display': 'flex',
        'width': '1fr',
        'margin': (1,),
    },

    'button@content.history-table-cell': {
        'font_size': 16,
        
    }
    
}
style = StyleManager()

for selector, property in style_dict.items():
    for key, value in property.items():
        style.set_style(Selector.parse(selector), key, value)
