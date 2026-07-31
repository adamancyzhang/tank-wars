# game/sprites/enemy.py
import random

from game import settings as s
from game.sprites.tank import Tank

ENEMY_COLORS = {"basic": "gray", "fast": "blue", "power": "brown", "armor": "white"}


class EnemyTank(Tank):
    def __init__(self, x, y, kind="basic", flashing=False):
        cfg = s.ENEMY_TYPES[kind]
        super().__init__(x, y, dir=2, speed=cfg["speed"], hp=cfg["hp"])
        self.kind = kind
        self.flashing = flashing      # 闪烁敌坦(掉落道具)
        self.decide_timer = 0
        self.spawn_blink = s.SPAWN_BLINK
        self._blocked_frames = 0
        self.fire_timer = cfg["fire_interval"] // 2   # 出生后较快开火
        self.rng = random.Random()

    @property
    def color_key(self):
        return ENEMY_COLORS[self.kind]

    @property
    def at_tile_center(self):
        return (min(self.x % s.TILE, s.TILE - (self.x % s.TILE)) <= 1 and
                min(self.y % s.TILE, s.TILE - (self.y % s.TILE)) <= 1)

    def decide(self, m, tanks, player_pos, base_pos):
        """格点决策:75% 朝目标贪心(fast 追玩家,其余冲基地),25% 加权随机
        (延续当前方向权重高;power/armor 额外偏爱向下);禁止 180° 掉头。
        tanks 参与合法性检查(避免被坦克堵死时仍选死路)。
        进入底部区域(y>240)后进入"基地冲击"阶段:目标锁定最近护栏格,
        贪心概率提高到 0.9,保证敌军持续施压基地。"""
        options = [d for d in range(4) if d != (self.dir + 2) % 4]
        valid = [d for d in options if self.can_move_dir(m, tanks, d)]
        if not valid:
            valid = [self.dir]
        sieging = self.y > 240
        if sieging:
            target = self._siege_target()
            greedy_p = 0.9
        else:
            target = player_pos if self.kind == "fast" else base_pos
            greedy_p = 0.75
        if self.rng.random() < greedy_p and valid:
            chosen = min(valid, key=lambda d: self._dist_after(d, target))
        else:
            weights = []
            for d in valid:
                w = 3 if d == self.dir else 1
                if self.kind in ("power", "armor") and d == 2:
                    w += 2
                weights.append(w)
            chosen = self.rng.choices(valid, weights=weights)[0]
        self.dir = chosen
        self.want_dir = chosen

    def _siege_target(self):
        """基地冲击阶段目标:离自己最近的护栏格(优先 y 接近的)。"""
        guards = [(9, 19), (10, 19), (11, 19), (9, 20), (11, 20)]
        gx, gy = min(guards, key=lambda g: abs(g[1] * 16 + 8 - self.y)
                     + abs(g[0] * 16 + 8 - self.x))
        return (gx * 16 + 8, gy * 16 + 8)

    def _dist_after(self, d, target):
        dx, dy = s.DIR_VECTORS[d]
        nx, ny = self.x + dx * 16, self.y + dy * 16
        return abs(nx - target[0]) + abs(ny - target[1])

    def hammer_p(self):
        """拆墙火力概率:一律取自 settings,防硬编码漂移。"""
        return s.ENEMY_TYPES[self.kind]["hammer_p"]

    def update(self, m, tanks, player_pos, base_pos, bullets, allow_fire=True):
        cfg = s.ENEMY_TYPES[self.kind]
        if self.spawn_blink > 0:          # 出生闪烁期间无敌、不动
            self.spawn_blink -= 1
            return
        if self.frozen:                   # 时钟冻结
            return
        # 独立开火计时(与移动决策解耦,经典射速)
        self.fire_timer -= 1
        if allow_fire and self.fire_timer <= 0 and self.fire_cd <= 0:
            self.fire_timer = cfg["fire_interval"]
            if self.rng.random() < cfg["fire_p"]:
                self._fire(bullets)
        if self.decide_timer <= 0 and self.at_tile_center:
            self.decide(m, tanks, player_pos, base_pos)
            self.decide_timer = cfg["decide_every"]
        self.decide_timer -= 1
        before = (self.x, self.y)
        super().update(m, tanks)
        if (self.x, self.y) == before:
            self._blocked_frames += 1
            world_blocked = not self.can_move_dir(m, [], self.dir)   # 只看墙
            if world_blocked:
                # 贴墙:持续轰墙(拆砖/拆护栏,经典行为),60 帧不破才放弃
                if allow_fire and self.fire_cd <= 0 \
                        and self.rng.random() < self.hammer_p():
                    self._fire(bullets)
                if self._blocked_frames > 60:
                    self.decide(m, tanks, player_pos, base_pos)
                    self._blocked_frames = 0
            else:
                # 被坦克挡(墙是通的)→ 3 帧后重新决策,避免卡死
                if self._blocked_frames > 3:
                    self.decide(m, tanks, player_pos, base_pos)
                    self._blocked_frames = 0
        else:
            self._blocked_frames = 0

    def _fire(self, bullets):
        # 每台敌坦场上最多 1 发
        if any(b.owner is self and b.alive for b in bullets):
            return
        from game.sprites.bullet import Bullet
        cx, cy = self.x + s.TILE / 2, self.y + s.TILE / 2
        if self.dir in (0, 2):
            bx, by = cx - 3, cy - 5
        else:
            bx, by = cx - 5, cy - 3
        b = Bullet(bx, by, self.dir,
                   s.ENEMY_BULLET_SPEED[self.kind],
                   powered=s.ENEMY_TYPES[self.kind]["steel"], owner=self)
        bullets.append(b)
        self.fire_cd = s.FIRE_COOLDOWN