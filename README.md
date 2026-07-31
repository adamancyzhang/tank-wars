<p align="center">
  <img src="docs/screenshots/title.png" alt="Tank Wars 标题画面" width="100%">
</p>

<p align="center">
  <img src="assets/images/logo.png" alt="Tank Wars Logo" width="80%">
</p>

# Tank Wars 坦克大战

经典 Battle City(红白机《坦克大战》)玩法的现代像素复刻版,单人/双人同屏。

## 游戏画面

| 战斗 | 道具 | 半毁墙体 |
|:---:|:---:|:---:|
| <img src="docs/screenshots/battle.png" alt="战斗画面" width="100%"> | <img src="docs/screenshots/items.png" alt="道具掉落" width="100%"> | <img src="docs/screenshots/damaged_wall.png" alt="半毁砖墙" width="100%"> |

- **战斗**:第 2 关水域/钢墙地图,与 4 种敌坦对抗
- **道具**:击毁闪烁敌坦掉落 6 种经典道具(图中为星星升级)
- **半毁墙体**:砖墙按 8x8 子块破坏并显示缺口,子弹可穿过已毁部分

## 运行

### 推荐:uv

项目使用 [uv](https://docs.astral.sh/uv/) 管理依赖(见 `pyproject.toml`)。

```bash
# 首次安装依赖(含测试依赖)
uv sync --extra dev

# 启动游戏
uv run python main.py

# 运行测试
uv run pytest
```

### 备选:pip

```bash
pip install pygame pytest
python main.py
```

## 操作

| 功能 | 按键 |
|---|---|
| 标题:选择模式 | `1` = 单人,`2` = 双人,`回车` = 开始 |
| P1 移动 | `W A S D` |
| P1 射击 | `空格` |
| P2 移动 | `方向键` |
| P2 射击 | `K` |
| 暂停 / 继续 | `P` 或 `Esc` |
| 暂停中退出 | `Q` |

## 玩法

保卫地图底部的基地(鹰徽)。敌人从顶部 3 个出生点涌入:

- **4 种敌坦**:基础(随机游走)/ 快速(高速追玩家)/ 强力(子弹可破钢墙)/ 重型(4 血,冲基地)
- **地形**:砖墙(可破坏)/ 钢墙(需满级子弹)/ 水域(不可通行)/ 草地(隐藏坦克)/ 冰面(打滑)
- **道具**(击毁金色闪烁敌坦掉落):⭐星星(升级)/ 🪖头盔(10s 无敌)/ 🛠铲子(基地墙钢化 15s)/ ⏱时钟(冻结敌人 10s)/ 💣手雷(全灭)/ 🚗坦克(+1 命)
- 消灭全部敌人过关,共 5 关;基地被毁或生命耗尽则游戏结束
- 20,000 分奖励 1 命;最高分保存在 `highscore.txt`

## 资源

全部美术与音频由 `tools/generate_assets.py` 程序化生成(NES 风格芯片音乐 + 像素贴图,无版权素材)。修改生成器后重新生成:

```bash
bash tools/regenerate_assets.sh     # 内部自动使用 uv run(无 uv 时回退系统 python)
```

## 开发

```bash
# 无头冒烟运行(自动战斗,验证不崩溃)
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy uv run python main.py --frames 600 --autoplay

# 走查模式:满级+无敌(仅用于流程验证)
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy uv run python main.py --autoplay --god

# 单元测试(41 项)
uv run pytest

# 依赖管理
uv add <包>          # 新增运行依赖
uv add <包> --dev    # 新增开发依赖
uv sync              # 按 pyproject.toml 同步环境
```

## 代码结构

```
main.py              入口(argparse + 主循环)
pyproject.toml       uv 依赖与 pytest 配置
game/settings.py     全部常量(速度/尺寸/敌人参数/道具时长)
game/game_state.py   状态机 TITLE/INTRO/PLAY/STAGE_CLEAR/GAME_OVER/PAUSE
game/map.py          瓦片网格/子块破坏/碰撞
game/stages.py       5 关 ASCII 手绘地图 + 敌军配置
game/sprites/        坦克/敌坦/子弹/道具/特效
game/sprites/entity.py   Entity 基类(生命/受击/死亡统一语义) + WallCell(墙子块)
game/ui.py           标题/开场/HUD/暂停/过关/结束界面
tools/               资源生成器(贴图 + 芯片音乐)
tests/               单元测试(无头驱动)
```