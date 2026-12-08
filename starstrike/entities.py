"""Paddle and ball entities used by the game."""

import math
import random

import pygame

from .constants import (
    BALL_BASE_SPEED,
    BALL_MAX_SPEED,
    BALL_RADIUS,
    BALL_SPEED_INCREMENT,
    HEIGHT,
    PADDLE_HEIGHT,
    PADDLE_SPEED,
    PADDLE_WIDTH,
)


class Paddle:
    """A vertically moving paddle constrained to the arena."""

    def __init__(self, x: int, speed: float = PADDLE_SPEED) -> None:
        self.rect = pygame.Rect(
            x,
            HEIGHT // 2 - PADDLE_HEIGHT // 2,
            PADDLE_WIDTH,
            PADDLE_HEIGHT,
        )
        self.speed = speed
        self._y = float(self.rect.y)

    def move(self, direction: int, dt: float) -> None:
        self._y += direction * self.speed * dt
        self._clamp_to_arena()

    def track(self, target_y: float, dt: float) -> None:
        target_top = target_y - self.rect.height / 2
        distance = target_top - self._y
        step = self.speed * dt
        self._y += max(-step, min(step, distance))
        self._clamp_to_arena()

    def _clamp_to_arena(self) -> None:
        self._y = max(0.0, min(self._y, HEIGHT - self.rect.height))
        self.rect.y = round(self._y)


class Ball:
    """A ball with simple wall and paddle response physics."""

    def __init__(self) -> None:
        self.position = pygame.Vector2(0, 0)
        self.velocity = pygame.Vector2(0, 0)
        self.speed = BALL_BASE_SPEED
        self.rect = pygame.Rect(0, 0, BALL_RADIUS * 2, BALL_RADIUS * 2)
        self.reset()

    def reset(self) -> None:
        self.position.update(480, HEIGHT / 2)
        self.velocity.update(0, 0)
        self.speed = BALL_BASE_SPEED
        self._sync_rect()

    def serve(self, direction: int, rng: random.Random) -> None:
        vertical_ratio = rng.uniform(-0.45, 0.45)
        velocity = pygame.Vector2(direction, vertical_ratio).normalize()
        self.position.update(480, HEIGHT / 2)
        self.speed = BALL_BASE_SPEED
        self.velocity = velocity * self.speed
        self._sync_rect()

    def update(self, dt: float) -> None:
        self.position += self.velocity * dt

        if self.position.y - BALL_RADIUS <= 0:
            self.position.y = BALL_RADIUS
            self.velocity.y = abs(self.velocity.y)
        elif self.position.y + BALL_RADIUS >= HEIGHT:
            self.position.y = HEIGHT - BALL_RADIUS
            self.velocity.y = -abs(self.velocity.y)

        self._sync_rect()

    def bounce_from_paddle(self, paddle: Paddle, direction: int) -> None:
        offset = (self.position.y - paddle.rect.centery) / (paddle.rect.height / 2)
        angle = max(-1.0, min(1.0, offset)) * math.radians(58)
        self.speed = min(self.speed * BALL_SPEED_INCREMENT, BALL_MAX_SPEED)
        self.velocity.update(direction * math.cos(angle), math.sin(angle))
        self.velocity *= self.speed

        if direction > 0:
            self.position.x = paddle.rect.right + BALL_RADIUS + 1
        else:
            self.position.x = paddle.rect.left - BALL_RADIUS - 1
        self._sync_rect()

    def _sync_rect(self) -> None:
        self.rect.center = round(self.position.x), round(self.position.y)
