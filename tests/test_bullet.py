# tests/test_bullet.py
import pytest
from game.map import Map
from game.sprites.bullet import Bullet
from game import settings as s


def test_hits_brick_and_destroys_sub():
    m = Map(["B" * 21 for _ in range(21)])
    b = Bullet(0, 32, 0, speed=4.0, powered=False)   # dir=0 向上,起点在场内
    result, victim, tx, ty, sx, sy = b.step(m, [])
    assert result == "destroy"
    assert victim is None
    assert (tx, ty) == (0, 2)                    # 向上:起点 (0,32) → 行 2


def test_edge_graze_hits_tank():
    """回归 14.1:子弹边缘擦中坦克必须命中(不再二次查找 victim)。"""
    from game.sprites.tank import Tank
    m = Map(["." * 21 for _ in range(21)])
    enemy = Tank(96.0, 96.0, speed=1.0, hp=1)    # rect (97,97,14,14)
    b = Bullet(90, 93, 1, speed=6.0, powered=False)   # 中心 y=96,边缘擦过
    result, victim, *_ = b.step(m, [enemy])
    assert result == "tank"
    assert victim is enemy                        # 直接返回 victim


def test_sweep_hits_alive_sub_after_gap():
    """扫掠:穿过已毁半边后命中存活半边。"""
    m = Map(["B" * 21 for _ in range(21)])
    m.destroy_sub(0, 2, 0, 0)                    # 前方瓦片(0,2)左上已毁
    b = Bullet(7, 32, 0, speed=4.0, powered=False)   # x=7 覆盖左右两个子块
    result, _, tx, ty, sx, sy = b.step(m, [])
    assert result == "destroy"
    assert (tx, ty) == (0, 2)
    assert sx == 1                                # 穿过已毁左半,命中存活右半


def test_spark_on_steel():
    m = Map(["S" * 21 for _ in range(21)])
    b = Bullet(0, 16, 0, speed=4.0, powered=False)
    result, *_ = b.step(m, [])
    assert result == "spark"


def test_powered_destroys_steel():
    m = Map(["S" * 21 for _ in range(21)])
    b = Bullet(0, 16, 0, speed=4.0, powered=True)
    result, *_ = b.step(m, [])
    assert result == "destroy"


def test_passes_water():
    m = Map(["W" * 21 for _ in range(21)])
    b = Bullet(0, 16, 0, speed=4.0, powered=False)
    result, *_ = b.step(m, [])
    assert result == "pass"


def test_hits_tank():
    from game.sprites.tank import Tank
    m = Map(["." * 21 for _ in range(21)])
    b = Bullet(0, 16, 2, speed=4.0, powered=False)   # dir=2 向下
    t = Tank(0.0, 16.0, dir=0, speed=1.0, hp=1)
    result, *_ = b.step(m, [t])
    assert result == "tank"
    assert b.alive is False