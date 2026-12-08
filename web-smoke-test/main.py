"""Minimal Pygbag smoke test for the Codespaces forwarded port."""

import asyncio

import pygame


async def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((800, 450))
    pygame.display.set_caption("Starstrike Web Smoke Test")
    font = pygame.font.Font(None, 56)
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                running = False

        screen.fill((7, 10, 30))
        message = font.render("Hello from Starstrike!", True, (80, 235, 255))
        screen.blit(message, message.get_rect(center=screen.get_rect().center))
        pygame.display.flip()
        await asyncio.sleep(0)


asyncio.run(main())
