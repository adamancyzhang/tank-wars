# game/sprites/effects.py — 爆炸/火花/碎砖/枪口焰(帧动画)


class Explosion:
    """6 帧爆炸,中心坐标定位(24x24 贴图,以中心绘制)。"""

    def __init__(self, cx, cy):
        self.x, self.y = cx, cy
        self.t = 6
        self.alive = True

    def update(self):
        self.t -= 1
        self.alive = self.t > 0

    def draw(self, screen, assets, ox=0, oy=0):
        imgs = assets.effects.get("explosion")
        if imgs:
            img = imgs[6 - self.t]
            screen.blit(img, (ox + self.x - 12, oy + self.y - 12))


class Spark:
    """钢墙火花,短暂闪烁。"""

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.t = 10
        self.alive = True

    def update(self):
        self.t -= 1
        self.alive = self.t > 0

    def draw(self, screen, assets, ox=0, oy=0):
        img = assets.effects.get("spark")
        if img:
            screen.blit(img, (ox + self.x - 4, oy + self.y - 4))


class Debris:
    """砖墙碎块,飘散。"""

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.t = 14
        self.alive = True

    def update(self):
        self.t -= 1
        self.alive = self.t > 0

    def draw(self, screen, assets, ox=0, oy=0):
        img = assets.effects.get("debris")
        if img:
            screen.blit(img, (ox + self.x, oy + self.y))


class MuzzleFlash:
    """枪口火焰,3 帧。"""

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.t = 3
        self.alive = True

    def update(self):
        self.t -= 1
        self.alive = self.t > 0

    def draw(self, screen, assets, ox=0, oy=0):
        img = assets.effects.get("muzzle")
        if img:
            screen.blit(img, (ox + self.x - 4, oy + self.y - 4))
