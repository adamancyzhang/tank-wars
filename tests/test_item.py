# tests/test_item.py
from game import settings as s
from game.sprites.item import Item


def test_item_cycles_kinds():
    it = Item(0, 0)
    seen = set()
    for _ in range(300):
        seen.add(it.current_kind())
        it.update()
    assert seen == set(s.ITEM_KINDS)   # 循环切换覆盖全部 6 种


def test_item_despawns():
    it = Item(0, 0)
    for _ in range(s.ITEM_LIFETIME):
        it.update()
    assert it.alive is False


def test_pickup_rect():
    it = Item(0, 0)
    assert it.rect == (0, 0, 16, 16)
