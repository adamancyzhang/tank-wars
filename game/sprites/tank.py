# game/sprites/tank.py — 坦克基类(继承 Entity:网格对齐移动 + 碰撞)
from game import settings as s
from game.sprites.entity import Entity, rects_overlap


class Tank(Entity):
    def __init__(self, x, y, dir=2, speed=2.0, hp=1):
        super().__init__(x, y, s.TANK_SIZE, s.TANK_SIZE, hp)   # 16x16 贴图盒
        self.dir = dir
        self.speed = speed
        self.want_dir = dir
        self.fire_cd = 0
        self.frozen = False
        self.hit_flash = 0            # 受击闪烁帧数(敌人装甲用)

    @property
    def rect(self):                    # 覆写:碰撞盒内缩 1px → 14x14
        return (self.x + 1, self.y + 1, s.TANK_RECT, s.TANK_RECT)

    def _aligned(self, axis):
        v = self.x if axis == 0 else self.y
        return min(v % s.TILE, s.TILE - (v % s.TILE)) <= s.TURN_TOL

    def _snap(self):
        if self._aligned(0):
            self.x = round(self.x / s.TILE) * s.TILE
        if self._aligned(1):
            self.y = round(self.y / s.TILE) * s.TILE

    def set_want_dir(self, d):
        self.want_dir = d

    def can_move_dir(self, m, tanks, d):
        dx, dy = s.DIR_VECTORS[d]
        nx, ny = self.x + dx * self.speed, self.y + dy * self.speed
        if m.is_blocked_for_tank(nx, ny):
            return False
        left, top = nx + 1, ny + 1
        rect = (left, top, s.TANK_RECT, s.TANK_RECT)
        for t in tanks:
            if t is not self and rects_overlap(rect, t.rect):
                return False
        return True

    def update(self, m, tanks):
        if self.frozen:
            return
        # 1) 转向:想转向且垂直轴对齐 → 立即转并吸附
        if self.want_dir != self.dir:
            axis = 1 if self.want_dir in (1, 3) else 0
            if self._aligned(axis):
                self.dir = self.want_dir
                self._snap()
        # 2) 前进(带碰撞)
        dx, dy = s.DIR_VECTORS[self.dir]
        nx, ny = self.x + dx * self.speed, self.y + dy * self.speed
        left, top = nx + 1, ny + 1
        new_rect = (left, top, s.TANK_RECT, s.TANK_RECT)
        blocked_world = m.is_blocked_for_tank(nx, ny)
        blocked_tank = any(t is not self and rects_overlap(new_rect, t.rect)
                           for t in tanks)
        if not blocked_world and not blocked_tank:
            self.x, self.y = nx, ny
        # 3) 射击冷却
        if self.fire_cd > 0:
            self.fire_cd -= 1
        # 4) 受击闪烁计时
        if self.hit_flash > 0:
            self.hit_flash -= 1
