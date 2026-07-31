# game/highscore.py — 最高分读写
def load_highscore():
    try:
        with open("highscore.txt") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0


def save_highscore(value):
    with open("highscore.txt", "w") as f:
        f.write(str(value))
