import pygame
import sys
from settings import *
from game import Game


def main():
    pygame.init()
    pygame.display.set_caption("Tux Runner")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()

    game = Game(screen)

    running = True
    while running:
        for event in pygame.event.get():
            result = game.handle_event(event)
            if result == "quit":
                running = False

        game.update()
        game.draw()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
