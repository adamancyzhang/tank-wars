# tools/generate_assets.py — 程序化生成全部美术与音频资源(幂等,可重跑)
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_OUT = os.path.join(BASE, "assets", "images")
AUDIO_OUT = os.path.join(BASE, "assets", "audio")
os.makedirs(IMG_OUT, exist_ok=True)
os.makedirs(AUDIO_OUT, exist_ok=True)

PALETTE = {
    "brick": [(188, 74, 60), (150, 52, 42), (110, 38, 30)],   # 砖红三阶
    "steel": [(178, 188, 198), (130, 140, 152), (96, 104, 116)],
    "water": [(56, 110, 190), (40, 84, 158)],
    "grass": [(84, 168, 74), (60, 132, 56)],
    "ice":   [(168, 208, 232), (130, 170, 200)],
    "gold":  [(240, 196, 60), (196, 148, 32), (120, 88, 20)],
    "green": [(104, 200, 96), (72, 152, 64), (40, 96, 40)],
    "gray":  [(178, 178, 186), (132, 132, 142), (84, 84, 96)],
    "blue":  [(96, 150, 220), (60, 104, 176), (36, 64, 120)],
    "brown": [(196, 150, 88), (156, 110, 56), (104, 70, 36)],
    "white": [(232, 232, 240), (186, 186, 198), (132, 132, 148)],
}


def _img(data):
    return Image.fromarray(data)


# ============ 瓦片(16x16) ============

def make_brick():
    img = np.zeros((16, 16, 3), np.uint8)
    base, dark, shadow = PALETTE["brick"]
    img[:] = base
    for y in range(16):
        for x in range(16):
            if y in (7, 8) or (y % 8 == 7 and x % 8 == 0) or (y % 8 == 3 and x % 8 == 4):
                img[y, x] = dark
    for x in range(1, 15):
        img[1, x] = tuple(min(255, c + 40) for c in base)
    for x in range(1, 15):
        img[14, x] = shadow
    return _img(img)


def make_steel():
    img = np.zeros((16, 16, 3), np.uint8)
    light, base, dark = PALETTE["steel"]
    img[:] = base
    for y in range(16):
        img[y, 0:2] = light
        img[y, 14:16] = dark
    for (cx, cy) in [(3, 3), (12, 3), (3, 12), (12, 12)]:
        img[cy, cx] = light
    return _img(img)


def make_water(frame):
    img = np.zeros((16, 16, 3), np.uint8)
    c1, c2 = PALETTE["water"]
    img[:] = c1
    for x in range(16):
        for y in range(16):
            wave = (x + y + (frame * 2) % 8) % 8
            if wave in (0, 4):
                img[y, x] = c2
    return _img(img)


def make_grass():
    img = np.zeros((16, 16, 3), np.uint8)
    c1, c2 = PALETTE["grass"]
    img[:] = c1
    rng = np.random.default_rng(7)
    for _ in range(26):
        x, y = rng.integers(1, 15), rng.integers(1, 15)
        img[y, x] = c2
    return _img(img)


def make_ice():
    img = np.zeros((16, 16, 3), np.uint8)
    c1, c2 = PALETTE["ice"]
    img[:] = c1
    for y in range(16):
        img[y, y] = c2
        img[y, 15 - y] = c2
    return _img(img)


def make_base(frame):
    """基地鹰徽 16x16,2 帧高光闪烁。"""
    img = np.zeros((16, 16, 3), np.uint8)
    body = (200, 170, 60)
    dark = (120, 96, 30)
    shine = (255, 235, 140) if frame % 2 == 0 else body
    img[:] = (40, 44, 56)          # 背景
    # 鹰徽:简化的像素鹰
    for (x, y) in [(4, 5), (5, 4), (6, 4), (7, 3), (8, 3), (9, 4), (10, 4), (11, 5),
                   (4, 6), (11, 6), (5, 7), (10, 7), (6, 8), (9, 8), (7, 9), (8, 9),
                   (6, 10), (7, 10), (8, 10), (9, 10), (5, 11), (10, 11)]:
        img[y, x] = shine
    for (x, y) in [(7, 5), (8, 5)]:   # 眼睛
        img[y, x] = (30, 30, 40)
    return _img(img)


def generate_images():
    Image.fromarray(np.zeros((16, 16, 3), np.uint8)).save(f"{IMG_OUT}/empty.png")
    make_brick().save(f"{IMG_OUT}/brick.png")
    make_steel().save(f"{IMG_OUT}/steel.png")
    make_water(0).save(f"{IMG_OUT}/water_0.png")
    make_water(1).save(f"{IMG_OUT}/water_1.png")
    make_grass().save(f"{IMG_OUT}/grass.png")
    make_ice().save(f"{IMG_OUT}/ice.png")
    make_base(0).save(f"{IMG_OUT}/base_0.png")
    make_base(1).save(f"{IMG_OUT}/base_1.png")
    # 坦克:6 套配色 × 4 方向 × 2 帧
    for color in ("gold", "green", "gray", "blue", "brown", "white"):
        for d in range(4):
            for f in range(2):
                make_tank(color, d, f).save(f"{IMG_OUT}/tank_{color}_d{d}_f{f}.png")
    # 子弹(4 方向,黑底 colorkey)
    for d in range(4):
        make_bullet(d).save(f"{IMG_OUT}/bullet_d{d}.png")
    # 特效(RGBA)
    for i in range(6):
        make_explosion(i).save(f"{IMG_OUT}/explosion_{i}.png")
    make_spark().save(f"{IMG_OUT}/spark.png")
    make_debris().save(f"{IMG_OUT}/debris.png")
    make_muzzle().save(f"{IMG_OUT}/muzzle.png")
    make_shadow().save(f"{IMG_OUT}/shadow.png")
    # 道具图标(6 种,RGBA)
    for kind in ("star", "helmet", "shovel", "clock", "grenade", "tank"):
        make_item(kind).save(f"{IMG_OUT}/item_{kind}.png")
    # Logo(RGBA,标题画面与 README 共用)
    make_logo().save(f"{IMG_OUT}/logo.png")
    print("images ->", IMG_OUT)


# ============ 坦克(16x16,4 方向 × 2 帧) ============

def make_tank(palette_name, direction, frame):
    base, mid, dark = PALETTE[palette_name]
    img = np.zeros((16, 16, 3), np.uint8)
    # 向上朝向原型:履带左右、车身居中、炮塔+炮管朝上
    img[4:12, 1:3] = dark
    img[4:12, 13:15] = dark
    img[4:12, 3:13] = base
    img[4:8, 6:10] = mid
    img[1:4, 7:9] = mid
    # 履带纹理(帧动画:纹理滚动)
    off = (frame * 2) % 6
    tread = tuple(min(255, c + 40) for c in dark)
    for i in range(3):
        y = 5 + (i * 2 + off) % 6
        img[y, 1] = tread
        img[y, 14] = tread
    # 高光
    hl = tuple(min(255, c + 40) for c in base)
    img[4, 3:13] = hl
    img[4, 6:10] = hl
    if direction == 0:
        return _img(img)
    k = {1: 3, 2: 2, 3: 1}[direction]   # np.rot90:1=逆时针90°
    return _img(np.rot90(img, k))


def make_bullet(direction):
    img = np.zeros((16, 16, 3), np.uint8)
    if direction in (0, 2):
        x0, y0, w, h = 5, 3, 6, 10
    else:
        x0, y0, w, h = 3, 5, 10, 6
    img[y0:y0 + h, x0:x0 + w] = (255, 255, 255)
    glow = (140, 190, 255)
    for y in range(y0 - 1, y0 + h + 1):
        for x in range(x0 - 1, x0 + w + 1):
            if not (0 <= x < 16 and 0 <= y < 16):
                continue
            if img[y, x].sum() != 0:
                continue
            near = any(img[yy, xx].sum() != 0
                       for xx in range(max(0, x - 1), min(16, x + 2))
                       for yy in range(max(0, y - 1), min(16, y + 2)))
            if near:
                img[y, x] = glow
    return _img(img)


def make_explosion(frame):
    img = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(100 + frame)
    colors = [(255, 255, 255, 255), (255, 220, 80, 255), (255, 140, 40, 255),
              (200, 60, 30, 255), (120, 70, 50, 255), (60, 60, 60, 255)]
    c = colors[min(frame, 5)]
    for _ in range(5 + frame * 2):
        x = 12 + int(rng.integers(-9, 10))
        y = 12 + int(rng.integers(-9, 10))
        r = 2 + int(rng.integers(0, 3))
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    return img


def make_spark():
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([4, 0, 4, 7], fill=(255, 240, 160, 255))
    d.line([0, 4, 7, 4], fill=(255, 240, 160, 255))
    return img


def make_debris():
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for (x, y) in [(1, 1), (4, 2), (2, 5), (6, 4)]:
        d.rectangle([x, y, x + 1, y + 1], fill=(188, 74, 60, 255))
    return img


def make_muzzle():
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([1, 1, 6, 6], fill=(255, 230, 120, 255))
    d.ellipse([2, 2, 5, 5], fill=(255, 255, 220, 255))
    return img


def make_shadow():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 3, 15, 15], fill=(0, 0, 0, 80))
    return img


# ============ 道具(16x16 白描边图标) ============

def _icon_white_outline(d, shape_fn, color):
    """先画白色加粗版本,再叠彩色,形成白描边。"""
    for offset in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
        shape_fn(d, offset, (255, 255, 255, 255))
    shape_fn(d, (0, 0), color)


def make_item(kind):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "star":
        def sh(dd, o, c):
            cx, cy = 8 + o[0], 8 + o[1]
            dd.polygon([(cx, 1), (cx + 3, cy - 3), (cx + 6, 1), (cx + 3, cy + 5)], fill=c)
            dd.polygon([(1, cy), (cx - 3, cy + 3), (1, cy + 6), (cx + 5, cy + 3)], fill=c)
        _icon_white_outline(d, sh, (255, 220, 60, 255))
    elif kind == "helmet":
        def sh(dd, o, c):
            x, y = 3 + o[0], 5 + o[1]
            dd.arc([x, y, x + 10, y + 10], 180, 360, fill=c, width=3)
            dd.rectangle([x - 1, y + 8, x + 11, y + 10], fill=c)
        _icon_white_outline(d, sh, (200, 200, 210, 255))
    elif kind == "shovel":
        def sh(dd, o, c):
            x, y = o[0], o[1]
            dd.rectangle([7 + x, 2 + y, 9 + x, 9 + y], fill=(150, 100, 60, 255))
            dd.polygon([(4 + x, 12 + y), (12 + x, 12 + y), (8 + x, 15 + y)], fill=(180, 190, 200, 255))
        _icon_white_outline(d, sh, (150, 100, 60, 255))
    elif kind == "clock":
        def sh(dd, o, c):
            x, y = 3 + o[0], 3 + o[1]
            dd.ellipse([x, y, x + 10, y + 10], outline=c, width=2)
            dd.line([8 + o[0], 8 + o[1], 8 + o[0], 4 + o[1]], fill=c)
            dd.line([8 + o[0], 8 + o[1], 11 + o[0], 9 + o[1]], fill=c)
        _icon_white_outline(d, sh, (90, 160, 230, 255))
    elif kind == "grenade":
        def sh(dd, o, c):
            x, y = 4 + o[0], 6 + o[1]
            dd.ellipse([x, y, x + 8, y + 7], fill=c)
            dd.line([9 + o[0], 3 + o[1], 12 + o[0], 1 + o[1]], fill=c)
        _icon_white_outline(d, sh, (110, 180, 90, 255))
    elif kind == "tank":
        def sh(dd, o, c):
            x, y = 3 + o[0], 6 + o[1]
            dd.rectangle([x, y, x + 10, y + 5], fill=c)
            dd.rectangle([x + 3, y - 2, x + 5, y + 1], fill=c)
            dd.rectangle([x, y, x + 2, y + 5], fill=(90, 90, 100, 255))
            dd.rectangle([x + 8, y, x + 10, y + 5], fill=(90, 90, 100, 255))
        _icon_white_outline(d, sh, (235, 190, 60, 255))
    return img


# ============ Logo(512x160 像素金属风,README 与标题画面共用) ============
from PIL import ImageFont

LOGO_W, LOGO_H = 512, 160


def _pixelate(img, factor=4):
    """最近邻降采样再放大,形成像素阶梯感。"""
    w, h = img.size
    small = img.resize((max(1, w // factor), max(1, h // factor)),
                       Image.NEAREST)
    return small.resize((w, h), Image.NEAREST)


def _metal_text(text, size=84, factor=6):
    """渲染像素化金属文字(金→棕渐变 + 深描边),返回 (RGBA 图, 掩码)。"""
    font = ImageFont.load_default(size=size)
    canvas = Image.new("RGBA", (LOGO_W, LOGO_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    # 测量并居中
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x0, y0 = (LOGO_W - tw) // 2 - bbox[0], (LOGO_H - th) // 2 - bbox[1]
    # 描边:四个方向偏移(深棕)
    for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-3, -3), (3, 3)):
        d.text((x0 + ox, y0 + oy), text, font=font, fill=(70, 45, 15, 255))
    # 主体先画白色作为掩码
    d.text((x0, y0), text, font=font, fill=(255, 255, 255, 255))
    mask = canvas.split()[3]
    # 金属渐变填充(上金下棕)
    grad = Image.new("RGBA", (LOGO_W, LOGO_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(LOGO_H):
        t = y / LOGO_H
        r = int(255 - 70 * t)
        g = int(215 - 100 * t)
        b = int(80 - 45 * t)
        gd.line([(0, y), (LOGO_W, y)], fill=(r, g, b, 255))
    metal = Image.new("RGBA", (LOGO_W, LOGO_H), (0, 0, 0, 0))
    metal.paste(grad, (0, 0), mask)
    # 顶部高光条
    hl = Image.new("RGBA", (LOGO_W, LOGO_H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    for y in range(LOGO_H // 2):
        a = int(90 * (1 - y / (LOGO_H // 2)))
        hd.line([(0, y0 + y), (LOGO_W, y0 + y)], fill=(255, 255, 255, a))
    metal = Image.alpha_composite(metal, hl)
    # 辉光:金色模糊垫底
    glow = Image.new("RGBA", (LOGO_W, LOGO_H), (0, 0, 0, 0))
    glow.paste((255, 190, 60, 120), (0, 0), mask)
    glow = glow.filter(ImageFilter.GaussianBlur(8))
    return Image.alpha_composite(glow, _pixelate(metal, factor))


def make_logo():
    """Tank Wars Logo:像素坦克 + 金属字 + 履带装饰条。"""
    img = Image.new("RGBA", (LOGO_W, LOGO_H), (0, 0, 0, 0))
    # 1) 金属文字
    txt = _metal_text("TANK WARS", size=92, factor=6)
    img = Image.alpha_composite(img, txt)
    # 2) 履带装饰条(文字下方):深色底 + 金色像素齿
    d = ImageDraw.Draw(img)
    bar_y = LOGO_H - 26
    for x in range(0, LOGO_W, 4):
        d.rectangle([x, bar_y, x + 1, bar_y + 5], fill=(200, 170, 80, 220))
        d.rectangle([x + 2, bar_y + 7, x + 3, bar_y + 12], fill=(200, 170, 80, 220))
    d.rectangle([0, bar_y - 2, LOGO_W, bar_y - 1], fill=(90, 70, 40, 255))
    d.rectangle([0, bar_y + 14, LOGO_W, bar_y + 15], fill=(90, 70, 40, 255))
    # 3) 左上角像素坦克徽标(金色坦克放大 3 倍)
    tank = make_tank("gold", 2, 0)          # 向下朝向的坦克,贴文字左侧
    tank_big = tank.resize((48, 48), Image.NEAREST)
    img.alpha_composite(tank_big.convert("RGBA"), (14, 10))
    # 4) 徽标描边:整体压暗边缘强化对比
    d.rectangle([10, 6, 66, 60], outline=(255, 210, 120, 180), width=2)
    return img


# ============ 音频(NES 风格芯片音乐,numpy 合成) ============
import wave

SR = 22050


def _write_wav(name, samples):
    path = os.path.join(AUDIO_OUT, name)
    pcm = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def square(freq, dur, vol=0.4, duty=0.5):
    t = np.arange(int(dur * SR)) / SR
    wave_ = np.where((t * freq) % 1.0 < duty, vol, -vol)
    env = np.exp(-t * 3.5)
    return wave_ * env


def triangle(freq, dur, vol=0.35):
    t = np.arange(int(dur * SR)) / SR
    phase = (t * freq) % 1.0
    wave_ = 4 * vol * np.abs(phase - 0.5) - vol
    return wave_ * np.exp(-t * 2.5)


def noise(dur, vol=0.3):
    rng = np.random.default_rng(42)
    n = int(dur * SR)
    return rng.uniform(-vol, vol, n) * np.exp(-np.linspace(0, 5, n))


def sfx_shoot():
    return np.concatenate([square(880, 0.08, vol=0.4, duty=0.3), np.zeros(500)])


def sfx_explosion():
    return np.concatenate([noise(0.5, 0.5), np.zeros(2000)])


def sfx_steel_hit():
    return square(2200, 0.06, vol=0.25, duty=0.2)


def sfx_powerup():
    return np.concatenate([square(523, 0.1), square(659, 0.1), square(784, 0.15)])


def sfx_spawn():
    return np.concatenate([square(1200, 0.04, vol=0.2), square(1600, 0.04, vol=0.2)])


def sfx_base():
    return np.concatenate([noise(1.0, 0.6), square(60, 1.2, vol=0.5)])


def sfx_game_over():
    return np.concatenate([square(392, 0.2), square(330, 0.2), square(262, 0.3)])


def sfx_freeze():
    return np.concatenate([square(1568, 0.06, vol=0.25), square(1976, 0.06, vol=0.25)])


def bgm_battle():
    """8 小节循环:方波主旋律 + 三角低音。"""
    melody = [392, 392, 523, 392, 659, 587, 523, 494]
    bass = [98, 98, 131, 98, 165, 147, 131, 123]
    parts = []
    for m, b in zip(melody, bass):
        parts.append(square(m, 0.22, vol=0.3) + triangle(b, 0.22, vol=0.25))
    return np.concatenate(parts)


def bgm_title():
    melody = [262, 330, 392, 330, 262, 220, 196, 220]
    parts = [square(m, 0.5, vol=0.3) for m in melody]
    return np.concatenate(parts)


def bgm_stage_clear():
    return np.concatenate([square(523, 0.15), square(659, 0.15),
                           square(784, 0.15), square(1047, 0.4)])


def generate_audio():
    _write_wav("bgm_battle.wav", bgm_battle())
    _write_wav("bgm_title.wav", bgm_title())
    _write_wav("bgm_stage_clear.wav", bgm_stage_clear())
    _write_wav("sfx_shoot.wav", sfx_shoot())
    _write_wav("sfx_explosion.wav", sfx_explosion())
    _write_wav("sfx_steel_hit.wav", sfx_steel_hit())
    _write_wav("sfx_powerup.wav", sfx_powerup())
    _write_wav("sfx_spawn.wav", sfx_spawn())
    _write_wav("sfx_base.wav", sfx_base())
    _write_wav("sfx_game_over.wav", sfx_game_over())
    _write_wav("sfx_freeze.wav", sfx_freeze())
    print("audio ->", AUDIO_OUT)


if __name__ == "__main__":
    generate_images()
    generate_audio()