# game/ui.py — 全部界面绘制
import pygame

from game import settings as s


def _font(size):
    return pygame.font.Font(None, size)


def _text(screen, text, size, color, x, y, center=False):
    img = _font(size).render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(img, rect)
    return rect


def draw_title(screen, game):
    """标题画面:Logo + 模式选择 + 最高分。"""
    screen.fill(s.COL_BG)
    # Logo(程序化生成,512x160 居中偏上)
    logo = game.assets.tiles.get("logo")
    if logo is not None:
        rect = logo.get_rect(center=(s.WINDOW_W // 2, 100))
        screen.blit(logo, rect)
    else:
        _text(screen, "TANK WARS", 56, s.COL_ACCENT, s.WINDOW_W // 2, 90,
              center=True)
    _text(screen, "classic battle city remake", 20, s.COL_TEXT,
          s.WINDOW_W // 2, 170, center=True)
    # 模式菜单(闪烁提示)
    if (game.frame // 30) % 2 == 0:
        _text(screen, "PRESS 1 (1P) / 2 (2P)  +  ENTER", 24, s.COL_TEXT,
              s.WINDOW_W // 2, 230, center=True)
    mode_txt = "MODE: 1 PLAYER" if game.mode == 1 else "MODE: 2 PLAYERS"
    _text(screen, mode_txt, 24, (200, 200, 220), s.WINDOW_W // 2, 268, center=True)
    _text(screen, f"HI-SCORE  {game.highscore}", 26, s.COL_TEXT,
          s.WINDOW_W // 2, 312, center=True)
    _text(screen, "P  pause   Q  quit to title", 18, (140, 140, 160),
          s.WINDOW_W // 2, 352, center=True)


def draw_intro(screen, game):
    """开场:关卡编号 + 3-2-1 倒计时。"""
    screen.fill(s.COL_BG)
    game.draw_playfield(screen)          # 地图+坦克静态展示
    pygame.draw.rect(screen, (0, 0, 0, 160), (0, 0, s.WINDOW_W, s.WINDOW_H))
    _text(screen, f"STAGE {game.stage_no}", 48, s.COL_ACCENT,
          s.WINDOW_W // 2, 150, center=True)
    sec = game.intro_timer // 60 + 1
    _text(screen, str(sec), 72, s.COL_TEXT, s.WINDOW_W // 2, 230, center=True)


def draw_hud(screen, game):
    """右侧 HUD 面板。"""
    x, y = s.HUD_X, s.HUD_Y
    pygame.draw.rect(screen, s.COL_HUD_BG, (x, y, s.HUD_W, s.HUD_H))
    # 最高分
    _text(screen, "HI", 18, (140, 140, 160), x + 8, y + 6)
    _text(screen, str(game.highscore), 20, s.COL_TEXT, x + 8, y + 22)
    # 1P 分数
    _text(screen, "1P", 18, s.COL_ACCENT, x + 8, y + 50)
    p1 = game.players[0] if game.players else None
    if p1 is not None:
        _text(screen, str(p1.score), 20, s.COL_TEXT, x + 8, y + 66)
        # 生命(迷你坦克图标)
        for i in range(min(p1.lives, 5)):
            img = game.assets.tank_image("gold", 0, 0)
            if img:
                screen.blit(pygame.transform.scale(img, (12, 12)),
                            (x + 8 + i * 14, y + 88))
    if game.mode == 2 and len(game.players) > 1:
        _text(screen, "2P", 18, (120, 220, 120), x + 8, y + 108)
        p2 = game.players[1]
        _text(screen, str(p2.score), 20, s.COL_TEXT, x + 8, y + 124)
        for i in range(min(p2.lives, 5)):
            img = game.assets.tank_image("green", 0, 0)
            if img:
                screen.blit(pygame.transform.scale(img, (12, 12)),
                            (x + 8 + i * 14, y + 146))
    # 关卡
    _text(screen, "STAGE", 18, (140, 140, 160), x + 8, y + 172)
    _text(screen, str(game.stage_no), 24, s.COL_TEXT, x + 8, y + 188)
    # 剩余敌人
    _text(screen, "ENEMY", 18, (140, 140, 160), x + 8, y + 218)
    remaining = len(game.enemy_queue) + len(game.enemies)
    _text(screen, str(remaining), 24, s.COL_TEXT, x + 8, y + 234)
    # 道具生效计时
    ty = y + 264
    if game.shovel_timer > 0:
        _text(screen, f"SHOVEL {game.shovel_timer // 60}s", 16, (200, 160, 80),
              x + 8, ty)
        ty += 20
    if game.clock_timer > 0:
        _text(screen, f"FREEZE {game.clock_timer // 60}s", 16, (120, 180, 230),
              x + 8, ty)
        ty += 20
    helmet = max((p.invuln for p in game.players), default=0)
    if helmet > s.RESPAWN_INVULN:
        _text(screen, f"SHIELD {(helmet - s.RESPAWN_INVULN) // 60 + 1}s",
              16, (200, 200, 220), x + 8, ty)


def draw_pause(screen):
    screen.fill(s.COL_BG)
    _text(screen, "PAUSED", 48, s.COL_ACCENT, s.WINDOW_W // 2, 160, center=True)
    _text(screen, "P / ESC  resume      Q  quit to title", 22, s.COL_TEXT,
          s.WINDOW_W // 2, 220, center=True)


def draw_stage_clear(screen, game):
    screen.fill(s.COL_BG)
    _text(screen, "STAGE CLEAR!", 52, s.COL_ACCENT, s.WINDOW_W // 2, 150, center=True)
    _text(screen, f"SCORE  {max((p.score for p in game.players), default=0)}",
          26, s.COL_TEXT, s.WINDOW_W // 2, 210, center=True)
    if game.stage_no >= 5:
        _text(screen, "ALL STAGES COMPLETE!", 28, (140, 220, 140),
              s.WINDOW_W // 2, 250, center=True)
    _text(screen, "ENTER  continue", 20, (200, 200, 220), s.WINDOW_W // 2, 310,
          center=True)


def draw_game_over(screen, game):
    screen.fill(s.COL_BG)
    _text(screen, "GAME OVER", 56, (220, 80, 60), s.WINDOW_W // 2, 130, center=True)
    best = max((p.score for p in game.players), default=0)
    _text(screen, f"SCORE  {best}", 28, s.COL_TEXT, s.WINDOW_W // 2, 200, center=True)
    _text(screen, f"KILLS  {game.total_kills}", 24, s.COL_TEXT,
          s.WINDOW_W // 2, 240, center=True)
    if best >= game.highscore and best > 0:
        _text(screen, "NEW HI-SCORE!", 26, s.COL_ACCENT, s.WINDOW_W // 2, 275,
              center=True)
    _text(screen, "ENTER  back to title", 20, (200, 200, 220), s.WINDOW_W // 2,
          330, center=True)