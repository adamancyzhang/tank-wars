# game/sprites/entity.py — 一切具备生命/耐久/可被子弹交互的实体的基类
def rects_overlap(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


class Entity:
    """基类:位置/尺寸/生命/碰撞盒/受击/死亡回调。"""

    def __init__(self, x, y, w, h, hp):
        self.x, self.y = float(x), float(y)
        self.w, self.h = w, h
        self.max_hp = hp
        self.hp = hp
        self.alive = True

    @property
    def rect(self):          # 逻辑碰撞盒(可被子类覆写,如坦克内缩 1px)
        return (self.x, self.y, self.w, self.h)

    def take_damage(self, amount=1, source=None) -> bool:
        """扣血;hp<=0 置为死亡并回调 on_death;返回是否致死。
        已死实体免疫伤害。"""
        if not self.alive:
            return False
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
            self.on_death(source)
            return True
        return False

    def on_death(self, source=None):
        """子类覆写:死亡副作用(计分/掉落/爆炸)。"""
        pass

    def update(self, *args, **kwargs):
        pass


class WallCell(Entity):
    """可破坏瓦片的 8x8 子块(砖/钢/护栏)。材质语义由 Map 的瓦片字符决定
    (护栏在铲子期间按钢处理),WallCell 只承载生命状态。"""

    def __init__(self, x, y):
        super().__init__(x, y, 8, 8, hp=1)
