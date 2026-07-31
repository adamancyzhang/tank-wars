# game/sprites/bullet.py
from game import settings as s
from game.sprites.entity import Entity, rects_overlap


class Bullet(Entity):
    def __init__(self, x, y, dir, speed, powered=False, owner=None):
        w, h = (10, 6) if dir in (1, 3) else (6, 10)
        super().__init__(x, y, w, h, hp=1)
        self.dir = dir
        self.speed = speed
        self.powered = powered
        self.owner = owner          # 发射者(Tank 或 None)

    def step(self, m, tanks):
        """前进并检测碰撞。返回 (result, victim, tx, ty, sx, sy):
        'destroy'/'spark'/'base'/'tank'/'pass';result=='tank' 时 victim 非空。"""
        dx, dy = s.DIR_VECTORS[self.dir]
        self.x += dx * self.speed
        self.y += dy * self.speed
        # 越界
        if not (0 <= self.x < s.PLAYFIELD_W and 0 <= self.y < s.PLAYFIELD_H):
            self.take_damage(1)
            return ("pass", None, -1, -1, -1, -1)
        # 坦克命中:rect 重叠即命中,直接返回 victim(修复边缘擦中无伤害)
        for t in tanks:
            if t is not self.owner and t.alive and rects_overlap(self.rect, t.rect):
                self.take_damage(1, source=t)
                return ("tank", t, -1, -1, -1, -1)
        # 瓦片命中:扫掠检测(已毁子块为空洞)
        result, tx, ty, sx, sy = m.hit_rect(self.rect, self.dir, self.powered)
        if result in ("destroy", "spark", "base"):
            self.take_damage(1)
        return (result, None, tx, ty, sx, sy)
