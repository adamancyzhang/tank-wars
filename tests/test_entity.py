# tests/test_entity.py
from game.sprites.entity import Entity, rects_overlap


class Probe(Entity):
    def __init__(self, x=0, y=0, hp=3):
        super().__init__(x, y, 16, 16, hp)
        self.deaths = []

    def on_death(self, source=None):
        self.deaths.append(source)


def test_take_damage_non_lethal():
    e = Probe(hp=3)
    assert e.take_damage(1, source="gun") is False
    assert e.alive is True
    assert e.hp == 2


def test_take_damage_lethal_calls_on_death():
    e = Probe(hp=3)
    assert e.take_damage(3, source="gun") is True
    assert e.alive is False
    assert e.hp == 0
    assert e.deaths == ["gun"]          # on_death 收到 source


def test_dead_entity_immune():
    e = Probe(hp=1)
    e.take_damage(1)
    assert e.take_damage(1) is False    # 已死不再受击
    assert e.hp == 0


def test_rect():
    e = Probe(x=10, y=20)
    assert e.rect == (10, 20, 16, 16)


def test_rects_overlap():
    assert rects_overlap((0, 0, 10, 10), (5, 5, 10, 10)) is True
    assert rects_overlap((0, 0, 10, 10), (10, 10, 5, 5)) is False   # 贴边不算
