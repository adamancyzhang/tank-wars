# tests/test_tank.py
import pytest
from game.map import Map
from game.sprites.tank import Tank
from game import settings as s

EMPTY = ["." * 21 for _ in range(21)]


def test_moves_forward():
    m = Map(EMPTY)
    t = Tank(1.0, 1.0, dir=2, speed=2.0, hp=1)   # 向下
    t.update(m, [])
    assert t.y == pytest.approx(3.0)


def test_blocked_by_wall():
    lines = [list(r) for r in EMPTY]
    lines[1] = "." * 5 + "B" * 16
    m = Map(["".join(r) for r in lines])
    t = Tank(80.0, 0.0, dir=2, speed=2.0, hp=1)   # x=80 正对第 5 列砖墙
    t.update(m, [])
    assert t.y == pytest.approx(0.0)   # 被砖墙挡住


def test_blocks_other_tanks():
    m = Map(EMPTY)
    t1 = Tank(0.0, 0.0, dir=2, speed=2.0, hp=1)
    t2 = Tank(0.0, 8.0, dir=0, speed=2.0, hp=1)  # 迎面
    t1.update(m, [t2])
    assert t1.y == pytest.approx(0.0)


def test_turn_only_when_aligned():
    m = Map(EMPTY)
    t = Tank(0.0, 3.0, dir=2, speed=2.0, hp=1)   # y=3 未对齐网格
    t.set_want_dir(1)               # 想右转
    t.update(m, [])
    assert t.dir == 2               # y=5 距网格线 5px > 容差,不转
    for _ in range(6):              # y 依次 7,9,11,13,15 → 第 7 帧对齐
        t.update(m, [])
    assert t.dir == 1               # 对齐后自动转向
    assert t.x == pytest.approx(2.0)  # 转向后向右移动 2px