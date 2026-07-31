# game/sprites/player.py
import pygame

from game import settings as s
from game.sprites.bullet import Bullet
from game.sprites.tank import Tank

PLAYER_COLORS = ("gold", "green")


class PlayerTank(Tank):
    def __init__(self, x, y, color_id=0, keys="p1"):
        super().__init__(x, y, dir=0, speed=s.PLAYER_SPEED, hp=1)
        self.spawn_x, self.spawn_y = float(x), float(y)
        self.level = 0
        self.invuln = 0
        self.color_id = color_id
        self.keys = keys
        self.lives = s.PLAYER_LIVES
        self.score = 0
        self.last_bonus = 0          # 已发放的奖命档位
        self.god = False             # 走查模式标记(满级+无敌+双倍射速)

    @property
    def color_key(self):
        return PLAYER_COLORS[self.color_id]

    def handle_input(self, keys, bullets):
        if self.keys == "p1":
            d = (0 if keys[pygame.K_w] else
                 2 if keys[pygame.K_s] else
                 1 if keys[pygame.K_d] else
                 3 if keys[pygame.K_a] else None)
            fire = keys[pygame.K_SPACE]
        else:
            d = (0 if keys[pygame.K_UP] else
                 2 if keys[pygame.K_DOWN] else
                 1 if keys[pygame.K_RIGHT] else
                 3 if keys[pygame.K_LEFT] else None)
            fire = keys[pygame.K_k]
        if d is not None:
            self.set_want_dir(d)
        if fire:
            self.try_fire(bullets)

    def autoplay_update(self, game):
        """无头走查 bot:猎手——打视线内敌人;无视线目标则墙跟随导航追击
        最近敌人;无敌人时回守位。"""
        enemies = [e for e in game.enemies if e.spawn_blink <= 0]
        # 1) 视线内的敌人直接打(同行/同列)
        for e in enemies:
            if abs(e.x - self.x) < 4:
                self.set_want_dir(0 if e.y < self.y else 2)
                self.try_fire(game.bullets)
                return
            if abs(e.y - self.y) < 4:
                self.set_want_dir(3 if e.x < self.x else 1)
                self.try_fire(game.bullets)
                return
        # 2) 优先拦截基地威胁(y>288,按深入程度优先),否则追最近敌人
        if enemies:
            threats = [e for e in enemies if e.y > 288]
            if threats:
                t = max(threats, key=lambda e: e.y)     # 最深入基地的敌人
            else:
                t = min(enemies, key=lambda e: abs(e.x - self.x) + abs(e.y - self.y))
            self._move_toward(game, t.x, t.y)
            if abs(t.x - self.x) < 4:
                self.set_want_dir(0 if t.y < self.y else 2)
                self.try_fire(game.bullets)
            elif abs(t.y - self.y) < 4:
                self.set_want_dir(3 if t.x < self.x else 1)
                self.try_fire(game.bullets)
        else:
            self._move_toward(game, 192.0, 304.0)   # 基地右侧通道卡位

    def _move_toward(self, game, tx, ty):
        """朝目标移动;被墙挡住 12 帧后用右手法则绕行(右→左→掉头)。"""
        all_tanks = game.players + game.enemies
        dx, dy = tx - self.x, ty - self.y
        if abs(dx) > abs(dy):
            want = 3 if dx < 0 else 1
        else:
            want = 0 if dy < 0 else 2
        if not self.can_move_dir(game.map, all_tanks, want):
            self._stuck = getattr(self, "_stuck", 0) + 1
            if self._stuck > 12:
                for cand in ((want + 1) % 4, (want + 3) % 4, (want + 2) % 4):
                    if self.can_move_dir(game.map, all_tanks, cand):
                        want = cand
                        self._stuck = 0
                        break
        else:
            self._stuck = 0
        self.set_want_dir(want)

    def try_fire(self, bullets):
        if self.fire_cd > 0:
            return False
        cap = s.PLAYER_MAX_BULLETS[self.level] * (2 if self.god else 1)
        mine = [b for b in bullets if b.owner is self and b.alive]
        if len(mine) >= cap:
            return False
        cx, cy = self.x + s.TILE / 2, self.y + s.TILE / 2
        if self.dir in (0, 2):           # 竖直子弹 6x10
            bx, by = cx - 3, cy - 5
        else:                             # 水平子弹 10x6
            bx, by = cx - 5, cy - 3
        b = Bullet(bx, by, self.dir,
                   s.PLAYER_BULLET_SPEED[self.level],
                   powered=(self.level >= 3), owner=self)
        bullets.append(b)
        self.fire_cd = s.FIRE_COOLDOWN if not self.god else 2
        return True

    def respawn(self):
        self.alive = True
        self.hp = 1
        self.level = 0
        self.invuln = s.RESPAWN_INVULN
        self.x, self.y = self.spawn_x, self.spawn_y