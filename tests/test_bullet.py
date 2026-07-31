# tests/test_bullet.py
import pytest
from game.map import Map
from game.sprites.bullet import Bullet
from game import settings as s


def test_hits_brick_and_destroys_sub():
    m = Map(["B" * 21 for _ in range(21)])
    b = Bullet(0, 32, 0, speed=4.0, powered=False)   # dir=0 向上,起点在场内
    result, tx, ty, sx, sy = b.step(m, [])
    assert result == "destroy"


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