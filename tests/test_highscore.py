# tests/test_highscore.py
import os

from game import highscore
from game import settings as s


def test_roundtrip(monkeypatch):
    monkeypatch.chdir("/tmp")
    highscore.save_highscore(12345)
    assert highscore.load_highscore() == 12345
    if os.path.exists(s.HIGHSCORE_FILE):
        os.remove(s.HIGHSCORE_FILE)


def test_load_missing_returns_zero(monkeypatch):
    monkeypatch.chdir("/tmp")
    if os.path.exists(s.HIGHSCORE_FILE):
        os.remove(s.HIGHSCORE_FILE)
    assert highscore.load_highscore() == 0
