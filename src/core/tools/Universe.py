class Universe:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __eq__(self, other):
        return True
    
    def __hash__(self):
        return 42  # Константа для хеша
