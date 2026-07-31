# tests/test_item_effects.py
import pytest

from game import settings as s
from game.game_state import Game
from game.sprites.enemy import EnemyTank


@pytest.fixture()
def game():
    g = Game(1, autoplay=False)
    g.enemies = []
    return g


def test_star_upgrades_player(game):
    p = game.players[0]
    assert p.level == 0
    game.apply_item("star", p)
    assert p.level == 1


def test_star_caps_at_max(game):
    p = game.players[0]
    p.level = s.PLAYER_MAX_LEVEL
    game.apply_item("star", p)
    assert p.level == s.PLAYER_MAX_LEVEL


def test_helmet_gives_invuln(game):
    p = game.players[0]
    p.invuln = 0
    game.apply_item("helmet", p)
    assert p.invuln == s.HELMET_TIME


def test_shovel_steels_guards(game):
    game.apply_item("shovel", game.players[0])
    assert game.map.guard_is_steel is True
    assert game.shovel_timer == s.SHOVEL_TIME


def test_clock_freezes_enemies(game):
    e = EnemyTank(0, 0, kind="basic")
    game.enemies.append(e)
    game.apply_item("clock", game.players[0])
    assert e.frozen is True


def test_grenade_kills_all_enemies(game):
    e1 = EnemyTank(0, 0, kind="basic")
    e2 = EnemyTank(0, 16, kind="fast")
    game.enemies.append(e1)
    game.enemies.append(e2)
    game.apply_item("grenade", game.players[0])
    assert len(game.enemies) == 0
    assert game.players[0].score == 100 + 200     # 全灭计分


def test_tank_item_adds_life(game):
    p = game.players[0]
    before = p.lives
    game.apply_item("tank", p)
    assert p.lives == before + 1


def test_all_players_dead_game_over(game):
    g = Game(1)
    p1, = g.players
    p1.lives = 1
    g.kill_player(p1)
    assert g.state == "GAME_OVER"
