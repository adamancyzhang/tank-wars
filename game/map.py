# game/map.py
from game import settings as s
from game.sprites.entity import rects_overlap, WallCell


class Map:
    def __init__(self, lines):
        self.tiles = [list(row) for row in lines]          # 2D char
        # cells[ty][tx] = [[WallCell x4]] 或 None(不可破坏瓦片)
        self.cells = [[None] * s.GRID_W for _ in range(s.GRID_H)]
        for ty in range(s.GRID_H):
            for tx in range(s.GRID_W):
                ch = self.tiles[ty][tx]
                if ch in (s.T_BRICK, s.T_STEEL, s.T_GUARD):
                    self.cells[ty][tx] = [
                        [WallCell(tx * s.TILE + sx * s.SUB,
                                  ty * s.TILE + sy * s.SUB)
                         for sx in range(2)] for sy in range(2)]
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

    # ---------- 子块生命(WallCell) ----------
    def sub_alive(self, col, row, sx, sy):
        cells = self.cells[row][col]
        return bool(cells) and cells[sy][sx].alive

    def destroy_sub(self, col, row, sx, sy):
        cells = self.cells[row][col]
        if cells:
            cells[sy][sx].take_damage(1)
            self._sync_tile(col, row)

    def _sync_tile(self, col, row):
        """4 个子块全毁 → 瓦片变空地并释放 cells。"""
        cells = self.cells[row][col]
        if cells and not any(c.alive for row_c in cells for c in row_c):
            self.tiles[row][col] = s.T_EMPTY
            self.cells[row][col] = None

    def hit_cell(self, col, row, sx, sy, powered, source=None):
        """子弹命中一个 8x8 子块。返回 'destroy'/'spark'/'pass'。
        已毁子块视为空洞:子弹穿透继续(单向火力可拆完整面墙)。"""
        t = self.tile_at(col, row)
        if t == s.T_GUARD and self.guard_is_steel:
            t = s.T_STEEL
        cells = self.cells[row][col]
        if not cells:
            return "pass"
        cell = cells[sy][sx]
        if not cell.alive:
            return "pass"                     # 已毁子块是空洞 → 穿透
        if t == s.T_STEEL and not powered:
            return "spark"                    # 钢墙非强力弹 → 火花不破
        cell.take_damage(1, source)
        self._sync_tile(col, row)
        return "destroy"

    def hit_rect(self, rect, dir, powered):
        """扫掠检测:子弹矩形覆盖的所有瓦片/子块,按飞行方向返回第一个
        命中结果 (result, tx, ty, sx, sy)。速度约束:子块 8px,子弹每帧
        位移 ≤8px 时不会跳子块(当前最大速度 6px/帧,满足)。"""
        x, y, w, h = rect
        x0 = min(max(int(x // s.TILE), 0), s.GRID_W - 1)
        y0 = min(max(int(y // s.TILE), 0), s.GRID_H - 1)
        x1 = min(max(int((x + w - 1) // s.TILE), 0), s.GRID_W - 1)
        y1 = min(max(int((y + h - 1) // s.TILE), 0), s.GRID_H - 1)
        dx, dy = s.DIR_VECTORS[dir]
        for ty in (range(y0, y1 + 1) if dy >= 0 else range(y1, y0 - 1, -1)):
            for tx in (range(x0, x1 + 1) if dx >= 0 else range(x1, x0 - 1, -1)):
                t = self.tile_at(tx, ty)
                if t == s.T_BASE:
                    return ("base", tx, ty, -1, -1)
                if t in (s.T_BRICK, s.T_STEEL, s.T_GUARD) and self.cells[ty][tx]:
                    sx_r = range(1, -1, -1) if dx < 0 else range(2)
                    sy_r = range(1, -1, -1) if dy < 0 else range(2)
                    for sy in sy_r:
                        for sx in sx_r:
                            if not rects_overlap(
                                    rect, (tx * s.TILE + sx * s.SUB,
                                           ty * s.TILE + sy * s.SUB,
                                           s.SUB, s.SUB)):
                                continue
                            cell = self.cells[ty][tx][sy][sx]
                            if not cell.alive:
                                continue        # 空洞穿透
                            return (self.hit_cell(tx, ty, sx, sy, powered),
                                    tx, ty, sx, sy)
        return ("pass", -1, -1, -1, -1)

    def resolve_bullet(self, col, row, sx, sy, powered):
        return self.hit_cell(col, row, sx, sy, powered)

    # ---------- 绘制 ----------
    def draw(self, surface, assets, frame, ox=0, oy=0):
        """地面层:画空/冰/砖/钢/护栏/水/基地;草地留到覆盖层。
        可破坏瓦片按子块存活状态绘制(半毁显示缺口)。"""
        for ty in range(s.GRID_H):
            for tx in range(s.GRID_W):
                t = self.tiles[ty][tx]
                if t in (s.T_BASE, s.T_GRASS):
                    continue
                if self.cells[ty][tx]:
                    eff = s.T_STEEL if (t == s.T_GUARD and self.guard_is_steel) else t
                    parts = assets.tile_quadrants(eff, frame)
                    if parts:
                        for sy in range(2):
                            for sx in range(2):
                                if self.cells[ty][tx][sy][sx].alive:
                                    surface.blit(parts[(sx, sy)],
                                                 (ox + tx * s.TILE + sx * s.SUB,
                                                  oy + ty * s.TILE + sy * s.SUB))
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