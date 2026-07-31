# game/assets.py — 资源加载缓存
import os
import re

import pygame

from game import settings as s


class Assets:
    def __init__(self):
        self.tiles = {}
        self.tanks = {}
        self.bullets = {}
        self.effects = {}
        self.item_imgs = {}
        self._quad_cache = {}
        self._sounds = {}
        self._load_tiles()
        self._load_tanks()
        self._load_effects()

    def _load_tiles(self):
        d = s.ASSET_IMG_DIR
        for name in ("brick", "steel", "grass", "ice"):
            path = os.path.join(d, f"{name}.png")
            if os.path.exists(path):
                self.tiles[name] = pygame.image.load(path).convert()
        w0 = os.path.join(d, "water_0.png")
        w1 = os.path.join(d, "water_1.png")
        if os.path.exists(w0) and os.path.exists(w1):
            self.tiles["water"] = [
                pygame.image.load(w0).convert(),
                pygame.image.load(w1).convert(),
            ]
        if "brick" in self.tiles:
            self.tiles["guard"] = self.tiles["brick"]
        b0 = os.path.join(d, "base_0.png")
        b1 = os.path.join(d, "base_1.png")
        if os.path.exists(b0) and os.path.exists(b1):
            self.tiles["base"] = [
                pygame.image.load(b0).convert(),
                pygame.image.load(b1).convert(),
            ]
        logo_path = os.path.join(d, "logo.png")
        if os.path.exists(logo_path):
            self.tiles["logo"] = pygame.image.load(logo_path).convert_alpha()

    def tile_image(self, tile_char, frame):
        if tile_char == s.T_WATER:
            water = self.tiles.get("water")
            return water[(frame // 30) % 2] if water else None
        if tile_char == s.T_BASE:
            base = self.tiles.get("base")
            return base[(frame // 30) % 2] if base else None
        if tile_char == s.T_GUARD:
            return self.tiles.get("guard")
        key = {"B": "brick", "S": "steel", "G": "grass", "I": "ice"}.get(tile_char)
        return self.tiles.get(key) if key else None

    def tile_quadrants(self, tile_char, frame):
        """返回 {(sx, sy): 8x8 Surface},供半毁瓦片按存活子块绘制。"""
        key = (tile_char, frame // 30)
        if key in self._quad_cache:
            return self._quad_cache[key]
        img = self.tile_image(tile_char, frame)
        if img is None:
            return None
        parts = {}
        for sy in range(2):
            for sx in range(2):
                parts[(sx, sy)] = img.subsurface((sx * 8, sy * 8, 8, 8))
        self._quad_cache[key] = parts
        return parts

    def _load_tanks(self):
        d = s.ASSET_IMG_DIR
        pat = re.compile(r"tank_(\w+)_d(\d)_f(\d)\.png")
        for f in os.listdir(d):
            m = pat.match(f)
            if m:
                color, dstr, fstr = m.groups()
                img = pygame.image.load(os.path.join(d, f)).convert()
                img.set_colorkey((0, 0, 0))
                self.tanks.setdefault(color, {}).setdefault(int(dstr), {})[int(fstr)] = img
        for d in range(4):
            path = os.path.join(s.ASSET_IMG_DIR, f"bullet_d{d}.png")
            if os.path.exists(path):
                img = pygame.image.load(path).convert()
                img.set_colorkey((0, 0, 0))
                self.bullets[d] = img

    def _load_effects(self):
        d = s.ASSET_IMG_DIR
        ex = [os.path.join(d, f"explosion_{i}.png") for i in range(6)]
        if all(os.path.exists(p) for p in ex):
            self.effects["explosion"] = [pygame.image.load(p).convert_alpha() for p in ex]
        for name in ("spark", "debris", "muzzle", "shadow"):
            path = os.path.join(d, f"{name}.png")
            if os.path.exists(path):
                self.effects[name] = pygame.image.load(path).convert_alpha()
        self.item_imgs = {}
        for kind in ("star", "helmet", "shovel", "clock", "grenade", "tank"):
            path = os.path.join(d, f"item_{kind}.png")
            if os.path.exists(path):
                self.item_imgs[kind] = pygame.image.load(path).convert_alpha()

    def tank_image(self, color, dir, frame):
        return self.tanks.get(color, {}).get(dir, {}).get(frame)

    def bullet_image(self, dir):
        return self.bullets.get(dir)

    def sound(self, name):
        """加载并缓存音效;无声卡环境静默降级返回 None。"""
        if name in self._sounds:
            return self._sounds[name]
        path = os.path.join(s.ASSET_AUDIO_DIR, f"{name}.wav")
        try:
            if os.path.exists(path):
                snd = pygame.mixer.Sound(path)
                self._sounds[name] = snd
                return snd
        except pygame.error:
            pass
        self._sounds[name] = None
        return None