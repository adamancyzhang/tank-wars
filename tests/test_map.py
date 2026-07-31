# tests/test_map.py
import pytest
from game.map import Map
from game import settings as s
from game.stages import STAGES


@pytest.mark.parametrize("name", list(STAGES.keys()))
def test_stage_rows_are_21(name):
    lines = STAGES[name]["map"]
    assert len(lines) == 21, f"{name}: 行数 != 21"
    for i, row in enumerate(lines):
        assert len(row) == 21, f"{name} 第{i}行长度 {len(row)} != 21"
        assert set(row) <= set(".BSWGIE#"), f"{name} 第{i}行含非法字符"


def test_stage_has_base_and_guards():
    m = Map(STAGES["stage1"]["map"])
    assert m.tile_at(10, 20) == s.T_BASE
    for (cx, cy) in [(9, 19), (10, 19), (11, 19), (9, 20), (11, 20)]:
        assert m.tile_at(cx, cy) == s.T_GUARD


def test_spawn_points_clear():
    m = Map(STAGES["stage1"]["map"])
    for col, row in s.SPAWN_POINTS:
        assert m.tile_at(col, row) == s.T_EMPTY, f"出生点({col},{row})被堵"


def test_brick_sub_destruction():
    m = Map(["B" * 21 for _ in range(21)])
    assert m.tile_at(0, 0) == s.T_BRICK
    m.destroy_sub(0, 0, 0, 0)          # 打掉左上 8x8 子块
    assert m.sub_alive(0, 0, 0, 0) is False
    assert m.sub_alive(0, 0, 1, 1) is True
    assert m.tile_at(0, 0) == s.T_BRICK  # 仍有子块,瓦片保留


def test_brick_fully_destroyed_becomes_empty():
    m = Map(["B" * 21 for _ in range(21)])
    for sy in range(2):
        for sx in range(2):
            m.destroy_sub(0, 0, sx, sy)
    assert m.tile_at(0, 0) == s.T_EMPTY


def test_steel_requires_power():
    m = Map(["S" * 21 for _ in range(21)])
    assert m.resolve_bullet(0, 0, 0, 0, powered=False) == "spark"
    assert m.tile_at(0, 0) == s.T_STEEL
    assert m.resolve_bullet(0, 0, 0, 0, powered=True) == "destroy"
    assert m.sub_alive(0, 0, 0, 0) is False


def test_bullet_passes_destroyed_sub():
    """已摧毁的子块是空洞:子弹穿透继续(单向火力可拆完整面墙)。"""
    m = Map(["B" * 21 for _ in range(21)])
    m.destroy_sub(0, 0, 1, 1)
    assert m.resolve_bullet(0, 0, 1, 1, powered=False) == "pass"
    assert m.sub_alive(0, 0, 1, 1) is False    # 没有二次破坏,只是穿透


def test_bullet_passes_water_and_grass():
    m = Map(["W" * 21 for _ in range(21)])
    assert m.resolve_bullet(0, 0, 0, 0, powered=False) == "pass"
    m2 = Map(["G" * 21 for _ in range(21)])
    assert m2.resolve_bullet(0, 0, 0, 0, powered=False) == "pass"


def test_tank_cannot_leave_map():
    m = Map(["." * 21 for _ in range(21)])
    assert m.is_blocked_for_tank(-2, 0) is True
    assert m.is_blocked_for_tank(0, -2) is True
    assert m.is_blocked_for_tank(336, 336) is True
    assert m.is_blocked_for_tank(0, 0) is False