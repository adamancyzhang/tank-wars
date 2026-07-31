# game/settings.py — 全部游戏常量
WINDOW_W, WINDOW_H = 512, 384
FPS = 60

TILE = 16
SUB = 8                       # 子块尺寸(每瓦片 2x2)
GRID_W = GRID_H = 21
PLAYFIELD_X, PLAYFIELD_Y = 24, 24
PLAYFIELD_W = GRID_W * TILE   # 336
PLAYFIELD_H = GRID_H * TILE   # 336
HUD_X, HUD_Y = 376, 24
HUD_W = 128
HUD_H = PLAYFIELD_H

# 瓦片字符(与 stages.py 的 ASCII 地图对应)
T_EMPTY, T_BRICK, T_STEEL = ".", "B", "S"
T_WATER, T_GRASS, T_ICE = "W", "G", "I"
T_BASE, T_GUARD = "E", "#"

BLOCKED_FOR_TANK = {T_BRICK, T_STEEL, T_WATER, T_BASE, T_GUARD}

# 方向:0上 1右 2下 3左
DIR_VECTORS = [(0, -1), (1, 0), (0, 1), (-1, 0)]

TANK_SIZE = 16                # 贴图尺寸
TANK_RECT = 14                # 碰撞盒尺寸(每侧内缩 1px)
TURN_TOL = 2                  # 转向对齐容差(px)
MOVE_DECEL = 0.90             # 冰面惯性衰减系数

# 玩家
PLAYER_SPEED = 2.0
PLAYER_MAX_LEVEL = 3
PLAYER_LIVES = 3
EXTRA_LIFE_SCORE = 20000
RESPAWN_INVULN = 180          # 帧(3s)
HELMET_TIME = 600             # 帧(10s)
SHOVEL_TIME = 900             # 帧(15s)
CLOCK_TIME = 600              # 帧(10s)

# 子弹
BULLET_SIZES = {0: (6, 10), 1: (10, 6), 2: (10, 6), 3: (6, 10)}
PLAYER_BULLET_SPEED = {0: 4.0, 1: 6.0, 2: 6.0, 3: 6.0}
ENEMY_BULLET_SPEED = {"basic": 3.0, "fast": 4.0, "power": 5.0, "armor": 3.0}
PLAYER_MAX_BULLETS = {0: 1, 1: 1, 2: 2, 3: 2}
ENEMY_BULLET_CAP = 6          # 全场敌弹上限
FIRE_COOLDOWN = 10            # 帧

# 敌人
ENEMY_TYPES = {
    "basic": dict(speed=1.0, hp=1, score=100, steel=False, decide_every=3,
                  fire_interval=120, fire_p=0.5, hammer_p=0.08),
    "fast":  dict(speed=2.5, hp=1, score=200, steel=False, decide_every=1,
                  fire_interval=90, fire_p=0.5, hammer_p=0.06),
    "power": dict(speed=1.5, hp=1, score=300, steel=True,  decide_every=2,
                  fire_interval=100, fire_p=0.75, hammer_p=0.2),
    "armor": dict(speed=0.8, hp=4, score=400, steel=True,  decide_every=3,
                  fire_interval=90, fire_p=0.8, hammer_p=0.25),
}
MAX_ENEMIES_ON_SCREEN = {1: 4, 2: 6}   # 1P/2P
SPAWN_POINTS = [(2, 0), (10, 0), (18, 0)]   # (col,row)
SPAWN_INTERVAL = 90            # 帧
SPAWN_BLINK = 8                # 出生闪烁帧数
FLASHING_ENEMY_EVERY = 20      # 每消灭 20 个出 1 台闪烁敌坦

# 道具
ITEM_LIFETIME = 720            # 帧(12s)
ITEM_KINDS = ("star", "helmet", "shovel", "clock", "grenade", "tank")

# 计分
SCORES = {"basic": 100, "fast": 200, "power": 300, "armor": 400}

# 颜色(默认 UI/调试色;正式贴图由 generate_assets.py 生成)
COL_BG = (10, 12, 20)
COL_HUD_BG = (16, 18, 28)
COL_TEXT = (230, 230, 230)
COL_ACCENT = (255, 200, 60)

# 路径
ASSET_IMG_DIR = "assets/images"
ASSET_AUDIO_DIR = "assets/audio"
HIGHSCORE_FILE = "highscore.txt"
