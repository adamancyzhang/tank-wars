# tests/test_enemy.py
import pytest
from game.map import Map
from game.sprites.enemy import EnemyTank
from game import settings as s

EMPTY = ["." * 21 for _ in range(21)]


def test_no_180_reversal():
    """AI 决策不允许原地掉头(除非被完全堵死)。"""
    m = Map(EMPTY)
    e = EnemyTank(0, 0, kind="basic")
    e.dir = 0
    e.x, e.y = 0.0, 0.0          # 对齐格点
    e.decide(m, [], player_pos=(100, 100), base_pos=(160, 320))
    assert e.dir != 2            # 不会 180° 反转


def test_valid_directions_only():
    m = Map(EMPTY)
    e = EnemyTank(0, 0, kind="basic")
    e.dir = 0
    e.x, e.y = 0.0, 0.0
    for _ in range(200):
        e.decide(m, [], player_pos=(160, 160), base_pos=(160, 320))
        dx, dy = s.DIR_VECTORS[e.dir]
        assert not m.is_blocked_for_tank(e.x + dx, e.y + dy), "AI 选了非法方向"


def test_decide_avoids_tank_blocked_paths():
    """决策时考虑坦克碰撞:被其他坦克堵住的方向不应被选中。"""
    m = Map(EMPTY)
    e = EnemyTank(0, 0, kind="basic")
    blocker = EnemyTank(0, 16, kind="basic")   # 正下方挡住
    e.dir = 0
    e.x, e.y = 0.0, 0.0
    e.decide(m, [blocker], player_pos=(160, 160), base_pos=(160, 320))
    assert e.dir != 2            # 不会选被堵死的正下方


def test_armor_takes_four_hits():
    m = Map(EMPTY)
    e = EnemyTank(0, 0, kind="armor")
    assert e.hp == 4
    for _ in range(3):
        e.hp -= 1
    assert e.hp == 1
    e.hp -= 1
    assert e.hp == 0


def test_types_have_expected_stats():
    for kind in ("basic", "fast", "power", "armor"):
        cfg = s.ENEMY_TYPES[kind]
        assert cfg["hp"] >= 1
        assert cfg["score"] in (100, 200, 300, 400)
        assert 0 < cfg["speed"] <= 3


def test_spawn_blink_blocks_action():
    m = Map(EMPTY)
    e = EnemyTank(0, 0, kind="basic")
    assert e.spawn_blink == s.SPAWN_BLINK
    x0, y0 = e.x, e.y
    e.update(m, [], player_pos=(160, 160), base_pos=(160, 320), bullets=[])
    assert (e.x, e.y) == (x0, y0)          # 出生闪烁期不移动
    assert e.spawn_blink == s.SPAWN_BLINK - 1


def test_hammer_p_from_settings():
    """回归 14.3:拆墙火力必须取自 settings,不允许硬编码。"""
    e = EnemyTank(0, 0, kind="basic")
    assert e.hammer_p() == s.ENEMY_TYPES["basic"]["hammer_p"]
    assert e.hammer_p() != 0.35                    # 旧硬编码值


def test_hit_flash_counts_down():
    m = Map(EMPTY)
    e = EnemyTank(0, 0, kind="armor")
    e.spawn_blink = 0
    e.hit_flash = 10
    e.update(m, [], player_pos=(0, 0), base_pos=(0, 0), bullets=[])
    assert e.hit_flash == 9