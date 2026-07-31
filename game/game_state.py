# game/game_state.py — 状态机 TITLE/INTRO/PLAY/STAGE_CLEAR/GAME_OVER/PAUSE
import random

import pygame

from game import settings as s
from game import ui
from game.assets import Assets
from game.map import Map
from game.stages import STAGES, enemy_queue
from game.sprites.enemy import EnemyTank
from game.sprites.item import Item
from game.sprites.player import PlayerTank
from game.sprites.effects import Explosion, Spark, Debris
from game.sprites.tank import rects_overlap

INTRO_FRAMES = 180                    # 3 秒倒计时


class Game:
    def __init__(self, stage_no=1, autoplay=False, god=False):
        self.state = "TITLE"
        self.mode = 1
        self.stage_no = stage_no
        self.autoplay = autoplay
        self.god = god
        self.frame = 0
        self.assets = Assets()
        self.players = []
        self.enemies = []
        self.bullets = []
        self.effects = []
        self.items = []
        self.pending_items = []
        self.shake = 0
        self.base_alive = True
        self.intro_timer = 0
        self._pause_return = "PLAY"
        self._bgm_name = None
        from game.highscore import load_highscore
        self.highscore = load_highscore()
        self.start_stage(stage_no)    # 预加载第一关(标题画面时已就绪)
        self.state = "TITLE"          # 预加载不进 INTRO,停在标题

    # ---------- 音频 ----------
    def _sfx(self, name):
        """播放一次性音效;无音频环境静默。"""
        try:
            if pygame.mixer.get_init():
                snd = self.assets.sound(name)
                if snd:
                    snd.play()
        except pygame.error:
            pass

    def _bgm(self, name):
        """循环播放 BGM;切换状态时只重开一次。"""
        try:
            if pygame.mixer.get_init() and name != self._bgm_name:
                if self._bgm_name:
                    self.assets.sound(self._bgm_name).stop()
                snd = self.assets.sound(name)
                if snd:
                    snd.play(loops=-1)
                self._bgm_name = name
        except pygame.error:
            pass

    def _stop_bgm(self):
        try:
            if pygame.mixer.get_init() and self._bgm_name:
                self.assets.sound(self._bgm_name).stop()
                self._bgm_name = None
        except pygame.error:
            pass

    # ---------- 关卡 ----------
    def start_stage(self, stage_no):
        self.stage_no = stage_no
        name = f"stage{min(max(stage_no, 1), 5)}"
        self.map = Map(STAGES[name]["map"])
        self.bullets.clear()
        self.effects.clear()
        self.enemies.clear()
        self.items.clear()
        self.pending_items.clear()
        self.base_alive = True
        self.shake = 0
        self.enemy_queue = enemy_queue(name)
        self.spawn_timer = 0
        self.spawn_idx = 0
        self.total_kills = 0
        self.next_flash_spawned = False
        self.shovel_timer = 0
        self.clock_timer = 0
        self.map.guard_is_steel = False
        self.players = [PlayerTank(1 * s.TILE, 20 * s.TILE, color_id=0, keys="p1")]
        if self.mode == 2:
            self.players.append(PlayerTank(18 * s.TILE, 20 * s.TILE, color_id=1, keys="p2"))
        for p in self.players:
            p.invuln = s.RESPAWN_INVULN
            if self.god:
                p.level = s.PLAYER_MAX_LEVEL
                p.invuln = 10 ** 9        # 常驻无敌
                p.god = True
        self.state = "INTRO"
        self.intro_timer = INTRO_FRAMES

    def to_title(self):
        self.state = "TITLE"
        self.stage_no = 1
        from game.highscore import load_highscore
        self.highscore = load_highscore()

    @property
    def base_pos(self):
        return (10 * s.TILE + 8, 20 * s.TILE + 8)

    # ---------- 事件 ----------
    def handle_event(self, ev):
        if self.state == "TITLE":
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_1:
                    self.mode = 1
                elif ev.key == pygame.K_2:
                    self.mode = 2
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.start_stage(self.stage_no)
        elif self.state == "INTRO":
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_p, pygame.K_ESCAPE):
                self._pause_return = "INTRO"
                self.state = "PAUSE"
        elif self.state == "PLAY":
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_p, pygame.K_ESCAPE):
                self._pause_return = "PLAY"
                self.state = "PAUSE"
        elif self.state == "PAUSE":
            if ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = self._pause_return
                elif ev.key == pygame.K_q:
                    self.to_title()
        elif self.state == "STAGE_CLEAR":
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN,
                                                        pygame.K_KP_ENTER):
                if self.stage_no >= 5:
                    self.to_title()
                else:
                    self.start_stage(self.stage_no + 1)
        elif self.state == "GAME_OVER":
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN,
                                                        pygame.K_KP_ENTER):
                self.to_title()

    # ---------- 更新 ----------
    def update(self):
        self.frame += 1
        if self.state == "TITLE":
            self._bgm("bgm_title")
        elif self.state == "PLAY":
            self._bgm("bgm_battle")
            self.update_play()
        elif self.state == "INTRO":
            self._bgm("bgm_battle")
            self.intro_timer -= 1
            if self.intro_timer <= 0:
                self.state = "PLAY"
        elif self.state == "STAGE_CLEAR":
            self._stop_bgm()
        elif self.state == "GAME_OVER":
            self._stop_bgm()
        for e in self.effects:
            e.update()
        self.effects = [e for e in self.effects if e.alive]
        if self.shake > 0:
            self.shake -= 1

    def update_play(self):
        keys = pygame.key.get_pressed()
        all_tanks = self.players + self.enemies
        for p in self.players:
            if not p.alive:
                continue                        # 已死亡玩家不参与
            p.invuln = max(0, p.invuln - 1)
            if self.autoplay:
                p.autoplay_update(self)          # bot 自行控制开火
            else:
                p.handle_input(keys, self.bullets)   # 内部已含开火
            p.update(self.map, all_tanks)
        # 敌人波次调度 + AI
        self.update_spawning()
        enemy_bullets = [b for b in self.bullets if b.owner in self.enemies and b.alive]
        allow_fire = len(enemy_bullets) < s.ENEMY_BULLET_CAP
        for e in list(self.enemies):
            ppos = (self.players[0].x + s.TILE / 2, self.players[0].y + s.TILE / 2) \
                if self.players else self.base_pos
            e.update(self.map, all_tanks, ppos, self.base_pos, self.bullets,
                     allow_fire=allow_fire)
        # 子弹推进与命中
        for b in list(self.bullets):
            if not b.alive:
                continue
            result, victim, tx, ty, sx, sy = b.step(self.map, all_tanks)
            if result == "destroy":
                self.effects.append(Debris(tx * s.TILE + sx * s.SUB,
                                           ty * s.TILE + sy * s.SUB))
            elif result == "spark":
                self.effects.append(Spark(tx * s.TILE + sx * s.SUB,
                                          ty * s.TILE + sy * s.SUB))
                self._sfx("sfx_steel_hit")
            elif result == "base":
                self.destroy_base(b)
            elif result == "tank" and victim is not None:
                self.hit_tank(victim, b)
        # 敌我子弹对撞(经典规则)
        for i, b1 in enumerate(self.bullets):
            if not b1.alive:
                continue
            for b2 in self.bullets[i + 1:]:
                if not b2.alive or self._same_side(b1, b2):
                    continue
                if rects_overlap(b1.rect, b2.rect):
                    b1.take_damage(1, source=b2)
                    b2.take_damage(1, source=b1)
                    self.effects.append(Spark(b1.x + b1.w / 2 - 4,
                                              b1.y + b1.h / 2 - 4))
        self.bullets = [b for b in self.bullets if b.alive]
        # 道具生成/拾取 + 铲子/时钟计时
        self.update_items()
        self.update_item_timers()
        # 过关判定
        if not self.enemy_queue and not self.enemies:
            self.state = "STAGE_CLEAR"
            self._sfx("bgm_stage_clear")

    def _same_side(self, b1, b2):
        return (b1.owner in self.players) == (b2.owner in self.players)

    # ---------- 道具 ----------
    def update_items(self):
        """生成待掉落的道具 + 拾取判定。"""
        for (ix, iy) in self.pending_items:
            self.items.append(Item(ix, iy))
        self.pending_items.clear()
        for it in list(self.items):
            it.update()
            if not it.alive:
                self.items.remove(it)
                continue
            for p in self.players:
                if rects_overlap(it.rect, p.rect):
                    self.apply_item(it.current_kind(), p)
                    self.items.remove(it)
                    break

    def apply_item(self, kind, player):
        """道具效果。2P 归属:P1 未满级给 P1,否则给 P2。"""
        self._sfx("sfx_powerup")
        if kind == "star":
            if player.level < s.PLAYER_MAX_LEVEL:
                player.level += 1
            elif len(self.players) > 1 and self.players[0] is player:
                other = self.players[1]
                if other.level < s.PLAYER_MAX_LEVEL:
                    other.level += 1
        elif kind == "helmet":
            player.invuln = max(player.invuln, s.HELMET_TIME)
        elif kind == "shovel":
            self.shovel_timer = s.SHOVEL_TIME
            self.map.guard_is_steel = True
        elif kind == "clock":
            self.clock_timer = s.CLOCK_TIME
            self._sfx("sfx_freeze")
            for e in self.enemies:
                e.frozen = True
        elif kind == "grenade":
            for e in list(self.enemies):
                self.kill_enemy(e, silent=True)     # 全灭计分,不触发闪烁计数
                self.effects.append(Explosion(e.x + s.TILE / 2, e.y + s.TILE / 2))
        elif kind == "tank":
            player.lives += 1

    def update_item_timers(self):
        """铲子/时钟倒计时。"""
        if self.shovel_timer > 0:
            self.shovel_timer -= 1
            if self.shovel_timer <= 0:
                self.map.guard_is_steel = False
        if self.clock_timer > 0:
            self.clock_timer -= 1
            if self.clock_timer <= 0:
                for e in self.enemies:
                    e.frozen = False

    # ---------- 敌人调度 ----------
    def update_spawning(self):
        cap = s.MAX_ENEMIES_ON_SCREEN[self.mode]
        if self.spawn_timer > 0:
            self.spawn_timer -= 1
        if (self.enemy_queue and len(self.enemies) < cap and self.spawn_timer <= 0):
            col, row = s.SPAWN_POINTS[self.spawn_idx % 3]
            self.spawn_idx += 1
            px, py = col * s.TILE, row * s.TILE
            occupied = any(rects_overlap((px, py, s.TILE, s.TILE), t.rect)
                           for t in self.players + self.enemies)
            if occupied:
                return              # 出生点被占,等待
            kind = self.enemy_queue.pop(0)
            flashing = (self.total_kills > 0
                        and self.total_kills % s.FLASHING_ENEMY_EVERY == 0
                        and not self.next_flash_spawned)
            if flashing:
                self.next_flash_spawned = True
            e = EnemyTank(px, py, kind=kind, flashing=flashing)
            self.enemies.append(e)
            self.spawn_timer = s.SPAWN_INTERVAL
            self._sfx("sfx_spawn")

    # ---------- 命中结算 ----------
    def hit_tank(self, victim, bullet):
        if self.god and victim in self.players:
            return                              # 走查模式玩家无敌
        died = victim.take_damage(1, source=bullet.owner)
        victim.hit_flash = 10                   # 受击闪烁反馈
        self.effects.append(Explosion(victim.x + s.TILE / 2, victim.y + s.TILE / 2))
        self._sfx("sfx_explosion")
        if died:
            if victim in self.players:
                self.kill_player(victim)
            else:
                self.kill_enemy(victim, bullet=bullet)

    def kill_player(self, p):
        p.lives -= 1
        if p.lives <= 0:
            p.hp = 0
            if all(pl.lives <= 0 for pl in self.players):
                self.to_game_over()             # 全员生命耗尽
            return
        p.respawn()

    def kill_enemy(self, e, silent=False, bullet=None):
        if e not in self.enemies:
            return
        self.enemies.remove(e)
        scorer = bullet.owner if (bullet and bullet.owner in self.players) \
            else (self.players[0] if self.players else None)
        if scorer is not None:
            scorer.score += s.SCORES[e.kind]
            self.check_extra_life(scorer)
        if e.flashing and not silent:
            self.pending_items.append((e.x, e.y))     # 掉落道具
        if not silent:
            self.total_kills += 1
            if e.flashing:
                self.next_flash_spawned = False

    def check_extra_life(self, p):
        bonus = p.score // s.EXTRA_LIFE_SCORE
        while bonus > p.last_bonus:
            p.last_bonus += 1
            p.lives += 1

    def destroy_base(self, bullet):
        if not self.base_alive:
            return
        self.base_alive = False
        self.shake = 14
        self.effects.append(Explosion(self.base_pos[0], self.base_pos[1]))
        self._sfx("sfx_base")
        self.to_game_over()

    def to_game_over(self):
        """进入游戏结束:更新并保存最高分。"""
        from game.highscore import save_highscore
        best = max((p.score for p in self.players), default=0)
        if best > self.highscore:
            self.highscore = best
            save_highscore(best)
        self._sfx("sfx_game_over")
        self.state = "GAME_OVER"

    # ---------- 绘制 ----------
    def draw(self, screen):
        if self.state == "TITLE":
            ui.draw_title(screen, self)
        elif self.state == "INTRO":
            ui.draw_intro(screen, self)
        elif self.state == "PLAY":
            self.draw_playfield(screen)
            ui.draw_hud(screen, self)
        elif self.state == "PAUSE":
            ui.draw_pause(screen)
        elif self.state == "STAGE_CLEAR":
            ui.draw_stage_clear(screen, self)
        elif self.state == "GAME_OVER":
            ui.draw_game_over(screen, self)

    def draw_playfield(self, screen):
        """战斗画面(地图+坦克+子弹+特效+道具),供 PLAY/INTRO 复用。"""
        pygame.draw.rect(screen, s.COL_HUD_BG, (s.HUD_X, s.HUD_Y, s.HUD_W, s.HUD_H))
        ox, oy = s.PLAYFIELD_X, s.PLAYFIELD_Y
        if self.shake > 0:
            ox += random.randint(-2, 2)
            oy += random.randint(-2, 2)
        pygame.draw.rect(screen, (20, 22, 32), (ox, oy, s.PLAYFIELD_W, s.PLAYFIELD_H))
        self.map.draw(screen, self.assets, self.frame, ox, oy)     # 地面层
        for t in self.players + self.enemies:
            blink = (getattr(t, "invuln", 0) > 0 and not getattr(t, "god", False)
                     and (self.frame // 6) % 2 == 0)
            if isinstance(t, EnemyTank):
                blink = blink or (t.spawn_blink > 0 and (self.frame // 4) % 2 == 0)
                blink = blink or (t.frozen and (self.frame // 6) % 2 == 0)
                blink = blink or (t.flashing and (self.frame // 6) % 2 == 0)
                blink = blink or (t.hit_flash > 0 and (self.frame // 3) % 2 == 0)
            if blink:
                continue
            shadow = self.assets.effects.get("shadow")
            if shadow:
                screen.blit(shadow, (ox + t.x, oy + t.y + 1))
            img = self.assets.tank_image(t.color_key, t.dir, (self.frame // 15) % 2)
            if img:
                screen.blit(img, (ox + t.x, oy + t.y))
        for b in self.bullets:
            img = self.assets.bullet_image(b.dir)
            if img:
                screen.blit(img, (ox + b.x, oy + b.y))
        # 道具(循环显示图标)
        for it in self.items:
            img = self.assets.item_imgs.get(it.current_kind())
            if img:
                screen.blit(img, (ox + it.x, oy + it.y))
        for e in self.effects:
            e.draw(screen, self.assets, ox, oy)
        self.map.draw_grass(screen, self.assets, self.frame, ox, oy)  # 草地覆盖层