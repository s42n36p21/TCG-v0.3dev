class AutoID:
    _next_ID = 0

    def __new__(cls, *args, **kwargs):
        new = super().__new__(cls, *args, **kwargs)
        new.ID = cls._get_next_id()
        return new

    @classmethod
    def _get_next_id(cls):
        ID = cls._next_ID
        cls._next_ID += 1
        return ID