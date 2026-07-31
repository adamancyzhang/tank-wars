# game/map.py
from game import settings as s


class Map:
    def __init__(self, lines):
        self.tiles = [list(row) for row in lines]          # 2D char
        # subs[tile_y][tile_x][sub_y][sub_x] = 是否存活;仅砖/钢/护栏需要
        self.subs = [[[[True] * 2 for _ in range(2)] for _ in range(s.GRID_W)]
                     for _ in range(s.GRID_H)]
        self.guard_is_steel = False        # 铲子道具期间护栏按钢处理

    def tile_at(self, col, row):
        if not (0 <= col < s.GRID_W and 0 <= row < s.GRID_H):
            return s.T_STEEL                            # 边界视为钢墙
        return self.tiles[row][col]

    def is_blocked_for_tank(self, px, py):
        """坦克碰撞盒(14x14)覆盖的瓦片是否被阻挡;草地/冰面可通行。
        越出地图边界一律视为阻挡。"""
        left, top = px + 1, py + 1
        right, bottom = left + s.TANK_RECT - 1, top + s.TANK_RECT - 1
        if (left < 0 or top < 0
                or right >= s.GRID_W * s.TILE or bottom >= s.GRID_H * s.TILE):
            return True
        x0, y0 = int(left // s.TILE), int(top // s.TILE)
        x1, y1 = int(right // s.TILE), int(bottom // s.TILE)
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                t = self.tile_at(tx, ty)
                if t in s.BLOCKED_FOR_TANK:
                    return True
        return False

    def sub_alive(self, col, row, sx, sy):
        return self.subs[row][col][sy][sx]

    def destroy_sub(self, col, row, sx, sy):
        self.subs[row][col][sy][sx] = False
        if not any(any(self.subs[row][col][sy][sx] for sx in range(2)) for sy in range(2)):
            self.tiles[row][col] = s.T_EMPTY

    def _bullet_resolve_steel(self, col, row, sx, sy, powered):
        t = self.tile_at(col, row)
        if t == s.T_GUARD and self.guard_is_steel:
            t = s.T_STEEL
        if t == s.T_STEEL:
            if powered:
                self.destroy_sub(col, row, sx, sy)
                return "destroy"
            return "spark"
        return None

    def resolve_bullet(self, col, row, sx, sy, powered):
        """子弹命中一个 8x8 子块。返回 'destroy'/'spark'/'pass'/'base'。
        已摧毁的子块视为空洞:子弹穿透继续飞行(保证单向火力能拆完整面墙)。"""
        t = self.tile_at(col, row)
        if t == s.T_GUARD and self.guard_is_steel:
            t = s.T_STEEL
        if t in (s.T_WATER, s.T_GRASS, s.T_ICE):
            return "pass"
        if t == s.T_BRICK or t == s.T_GUARD:
            if not self.sub_alive(col, row, sx, sy):
                return "pass"             # 子块已毁 → 穿透
            self.destroy_sub(col, row, sx, sy)
            return "destroy"
        if t == s.T_STEEL:
            if powered:
                if not self.sub_alive(col, row, sx, sy):
                    return "pass"
                self.destroy_sub(col, row, sx, sy)
                return "destroy"
            return "spark"
        if t == s.T_BASE:
            return "base"
        return "pass"

    def draw(self, surface, assets, frame, ox=0, oy=0):
        """地面层:画空/冰/砖/钢/护栏/水/基地;草地留到覆盖层。"""
        for ty in range(s.GRID_H):
            for tx in range(s.GRID_W):
                t = self.tiles[ty][tx]
                if t in (s.T_BASE, s.T_GRASS):
                    continue
                img = assets.tile_image(t, frame)
                if img is not None:
                    surface.blit(img, (ox + tx * s.TILE, oy + ty * s.TILE))
        # 基地最后画(位于护栏中央)
        for ty in range(s.GRID_H):
            for tx in range(s.GRID_W):
                if self.tiles[ty][tx] == s.T_BASE:
                    img = assets.tile_image(s.T_BASE, frame)
                    if img is not None:
                        surface.blit(img, (ox + tx * s.TILE, oy + ty * s.TILE))

    def draw_grass(self, surface, assets, frame, ox=0, oy=0):
        """覆盖层:草地(坦克/子弹画在草地之下,实现隐匿)。"""
        for ty in range(s.GRID_H):
            for tx in range(s.GRID_W):
                if self.tiles[ty][tx] == s.T_GRASS:
                    img = assets.tile_image(s.T_GRASS, frame)
                    if img is not None:
                        surface.blit(img, (ox + tx * s.TILE, oy + ty * s.TILE))