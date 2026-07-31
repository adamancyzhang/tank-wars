# main.py — 入口
import argparse
import pygame


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=0, help="运行 N 帧后退出(0=无限,无头测试用)")
    ap.add_argument("--screenshot", type=str, default="", help="第 120 帧保存截图路径")
    ap.add_argument("--stage", type=int, default=1)
    ap.add_argument("--autoplay", action="store_true", help="P1 自动防守开火(无头走查用)")
    ap.add_argument("--god", action="store_true", help="走查模式:P1 满级+无敌(仅用于无头流程验证)")
    args = ap.parse_args()

    pygame.init()
    screen = pygame.display.set_mode((512, 384))
    clock = pygame.time.Clock()

    from game.game_state import Game
    game = Game(args.stage, args.autoplay, god=args.god)

    frame = 0
    running = True
    while running:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            game.handle_event(ev)
        game.update()
        game.draw(screen)
        pygame.display.flip()
        frame += 1
        if args.frames and frame >= args.frames:
            if args.screenshot and frame == args.frames:
                pygame.image.save(screen, args.screenshot)
            running = False
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()