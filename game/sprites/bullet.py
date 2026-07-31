# game/sprites/bullet.py
from game import settings as s
from game.sprites.tank import rects_overlap


class Bullet:
    def __init__(self, x, y, dir, speed, powered=False, owner=None):
        self.x, self.y = float(x), float(y)
        self.dir = dir
        self.speed = speed
        self.powered = powered
        self.owner = owner          # 发射者(Tank 或 None)
        self.alive = True
        self.w, self.h = (10, 6) if dir in (1, 3) else (6, 10)

    @property
    def rect(self):
        return (self.x, self.y, self.w, self.h)

    def step(self, m, tanks):
        """前进一格并检测碰撞。返回 (result, tx, ty, sx, sy):
        'destroy'/'spark'/'base'/'tank'/'pass'。"""
        dx, dy = s.DIR_VECTORS[self.dir]
        self.x += dx * self.speed
        self.y += dy * self.speed
        # 越界
        if not (0 <= self.x < s.PLAYFIELD_W and 0 <= self.y < s.PLAYFIELD_H):
            self.alive = False
            return ("pass", -1, -1, -1, -1)
        # 坦克命中
        for t in tanks:
            if t is not self.owner and rects_overlap(self.rect, t.rect):
                self.alive = False
                return ("tank", -1, -1, -1, -1)
        # 瓦片命中:找到子弹中心所在瓦片与子块(钳制到地图内,边缘视为钢墙)
        cx, cy = self.x + self.w / 2, self.y + self.h / 2
        tx = min(max(int(cx // s.TILE), 0), s.GRID_W - 1)
        ty = min(max(int(cy // s.TILE), 0), s.GRID_H - 1)
        sx = 0 if (cx % s.TILE) < s.SUB else 1
        sy = 0 if (cy % s.TILE) < s.SUB else 1
        result = m.resolve_bullet(tx, ty, sx, sy, self.powered)
        if result in ("destroy", "spark", "base"):
            self.alive = False
        return (result, tx, ty, sx, sy)
