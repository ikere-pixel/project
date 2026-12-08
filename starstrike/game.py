"""Game loop, presentation, input, and match rules."""

import asyncio
import random
from enum import Enum, auto

import pygame

from .constants import (
    AI_BASE_SPEED,
    AI_COLOR,
    AI_MAX_SPEED,
    BACKGROUND,
    BALL_COLOR,
    BALL_RADIUS,
    DIVIDER_COLOR,
    FPS,
    HEIGHT,
    MUTED_TEXT_COLOR,
    PADDLE_WIDTH,
    PLAYER_COLOR,
    STAR_COLOR,
    TEXT_COLOR,
    WIDTH,
    WINNING_SCORE,
)
from .entities import Ball, Paddle


class GameState(Enum):
    TITLE = auto()
    PLAYING = auto()
    VICTORY = auto()
    DEFEAT = auto()


class Game:
    """Owns the current match and renders each game state."""

    def __init__(self) -> None:
        self.rng = random.Random()
        self.player = Paddle(40)
        self.opponent = Paddle(WIDTH - 40 - PADDLE_WIDTH, speed=AI_BASE_SPEED)
        self.ball = Ball()
        self.player_score = 0
        self.opponent_score = 0
        self.state = GameState.TITLE
        self.pressed_keys: set[int] = set()
        self.stars = [
            (
                self.rng.randrange(WIDTH),
                self.rng.randrange(HEIGHT),
                self.rng.choice((1, 1, 1, 2)),
            )
            for _ in range(90)
        ]
        self.score_font = pygame.font.Font(None, 72)
        self.title_font = pygame.font.Font(None, 76)
        self.message_font = pygame.font.Font(None, 34)
        self.small_font = pygame.font.Font(None, 25)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle one event; return False when the application should quit."""
        if event.type == pygame.QUIT:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            if event.key in (pygame.K_w, pygame.K_s, pygame.K_UP, pygame.K_DOWN):
                self.pressed_keys.add(event.key)
            elif event.key == pygame.K_SPACE and self.state in (
                GameState.TITLE,
                GameState.VICTORY,
                GameState.DEFEAT,
            ):
                self.start_match()
            elif event.key == pygame.K_r and self.state in (
                GameState.VICTORY,
                GameState.DEFEAT,
            ):
                self.state = GameState.TITLE
        elif event.type == pygame.KEYUP:
            self.pressed_keys.discard(event.key)

        return True

    def start_match(self) -> None:
        self.player_score = 0
        self.opponent_score = 0
        self.player = Paddle(40)
        self.opponent = Paddle(WIDTH - 40 - PADDLE_WIDTH, speed=AI_BASE_SPEED)
        self.pressed_keys.clear()
        self.ball.serve(self.rng.choice((-1, 1)), self.rng)
        self.state = GameState.PLAYING

    def update(self, dt: float) -> None:
        if self.state is not GameState.PLAYING:
            return

        dt = min(dt, 1 / 30)
        moving_down = self.pressed_keys.intersection((pygame.K_s, pygame.K_DOWN))
        moving_up = self.pressed_keys.intersection((pygame.K_w, pygame.K_UP))
        direction = int(bool(moving_down)) - int(bool(moving_up))
        self.player.move(direction, dt)

        ai_speed = min(AI_BASE_SPEED + self.player_score * 24, AI_MAX_SPEED)
        self.opponent.speed = ai_speed
        target_y = self.ball.position.y if self.ball.velocity.x > 0 else HEIGHT / 2
        self.opponent.track(target_y, dt)

        self.ball.update(dt)
        if self.ball.velocity.x < 0 and self.ball.rect.colliderect(self.player.rect):
            self.ball.bounce_from_paddle(self.player, direction=1)
        elif self.ball.velocity.x > 0 and self.ball.rect.colliderect(self.opponent.rect):
            self.ball.bounce_from_paddle(self.opponent, direction=-1)

        if self.ball.position.x + BALL_RADIUS < 0:
            self._award_point(player_scored=False)
        elif self.ball.position.x - BALL_RADIUS > WIDTH:
            self._award_point(player_scored=True)

    def _award_point(self, player_scored: bool) -> None:
        if player_scored:
            self.player_score += 1
        else:
            self.opponent_score += 1

        if self.player_score >= WINNING_SCORE:
            self.state = GameState.VICTORY
        elif self.opponent_score >= WINNING_SCORE:
            self.state = GameState.DEFEAT
        else:
            self.ball.serve(1 if player_scored else -1, self.rng)

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND)
        for x, y, radius in self.stars:
            pygame.draw.circle(screen, STAR_COLOR, (x, y), radius)

        if self.state is GameState.TITLE:
            self._draw_title(screen)
            return

        self._draw_arena(screen)
        if self.state in (GameState.VICTORY, GameState.DEFEAT):
            self._draw_result(screen)

    def _draw_arena(self, screen: pygame.Surface) -> None:
        center_x = WIDTH // 2
        for y in range(12, HEIGHT, 26):
            pygame.draw.rect(screen, DIVIDER_COLOR, (center_x - 2, y, 4, 13))

        player_score = self.score_font.render(str(self.player_score), True, PLAYER_COLOR)
        opponent_score = self.score_font.render(str(self.opponent_score), True, AI_COLOR)
        screen.blit(player_score, (WIDTH // 2 - 88, 30))
        screen.blit(opponent_score, (WIDTH // 2 + 48, 30))

        pygame.draw.rect(screen, PLAYER_COLOR, self.player.rect, border_radius=5)
        pygame.draw.rect(screen, AI_COLOR, self.opponent.rect, border_radius=5)
        pygame.draw.circle(screen, BALL_COLOR, self.ball.rect.center, BALL_RADIUS)

    def _draw_title(self, screen: pygame.Surface) -> None:
        self._draw_centered(screen, "STARSTRIKE", self.title_font, PLAYER_COLOR, 175)
        self._draw_centered(screen, "GALACTIC PONG", self.message_font, AI_COLOR, 225)
        self._draw_centered(screen, "First to 7 points wins", self.small_font, TEXT_COLOR, 300)
        self._draw_centered(screen, "Press SPACE to start", self.message_font, TEXT_COLOR, 365)
        self._draw_centered(
            screen,
            "Move with W / S or the arrow keys",
            self.small_font,
            MUTED_TEXT_COLOR,
            405,
        )

    def _draw_result(self, screen: pygame.Surface) -> None:
        title = "YOU WIN!" if self.state is GameState.VICTORY else "GAME OVER"
        color = PLAYER_COLOR if self.state is GameState.VICTORY else AI_COLOR
        self._draw_centered(screen, title, self.title_font, color, 205)
        self._draw_centered(screen, "SPACE to play again  |  R for title", self.message_font, TEXT_COLOR, 285)

    @staticmethod
    def _draw_centered(
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        y: int,
    ) -> None:
        rendered = font.render(text, True, color)
        screen.blit(rendered, (WIDTH // 2 - rendered.get_width() // 2, y))


async def run_game() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Starstrike — Galactic Pong")
    clock = pygame.time.Clock()
    game = Game()
    running = True

    while running:
        dt = clock.tick(FPS) / 1000
        for event in pygame.event.get():
            if not game.handle_event(event):
                running = False

        game.update(dt)
        game.draw(screen)
        pygame.display.flip()
        await asyncio.sleep(0)


def main() -> None:
    asyncio.run(run_game())


if __name__ == "__main__":
    main()
