# game/sprites/item.py
from game import settings as s


class Item:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.timer = s.ITEM_LIFETIME
        self.alive = True

    @property
    def rect(self):
        return (self.x, self.y, s.TILE, s.TILE)

    def current_kind(self):
        idx = (s.ITEM_LIFETIME - self.timer) // 10 % len(s.ITEM_KINDS)
        return s.ITEM_KINDS[idx]

    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.alive = False
