# tests/conftest.py — 必须在 import pygame 前设置 dummy 驱动
import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


@pytest.fixture(scope="session", autouse=True)
def _pygame_display():
    """全局初始化 pygame + dummy 显示(供 Assets 加载贴图)。"""
    import pygame
    pygame.init()
    pygame.display.set_mode((512, 384))
    yield
    pygame.quit()
