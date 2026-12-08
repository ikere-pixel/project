import unittest
import random

import pygame

from starstrike.constants import BALL_RADIUS, HEIGHT
from starstrike.entities import Ball, Paddle


class PaddleTests(unittest.TestCase):
    def test_move_stays_within_arena(self) -> None:
        paddle = Paddle(20)

        paddle.move(-1, 1)
        self.assertEqual(paddle.rect.top, 0)

        paddle.move(1, 10)
        self.assertEqual(paddle.rect.bottom, HEIGHT)

    def test_track_moves_toward_target_without_overshooting(self) -> None:
        paddle = Paddle(20, speed=100)
        initial_y = paddle.rect.y

        paddle.track(HEIGHT - 1, 0.1)

        self.assertGreater(paddle.rect.y, initial_y)
        self.assertLessEqual(paddle.rect.centery, HEIGHT)


class BallTests(unittest.TestCase):
    def test_ball_bounces_off_top_wall(self) -> None:
        ball = Ball()
        ball.serve(1, random.Random(1))
        ball.position.y = BALL_RADIUS + 1
        ball.velocity.y = -100

        ball.update(0.1)

        self.assertEqual(ball.position.y, BALL_RADIUS)
        self.assertGreater(ball.velocity.y, 0)

    def test_paddle_return_changes_direction_and_increases_speed(self) -> None:
        paddle = Paddle(100)
        ball = Ball()
        ball.serve(1, random.Random(1))
        ball.position.update(paddle.rect.left - BALL_RADIUS, paddle.rect.centery)
        ball.update(0)
        previous_speed = ball.speed

        ball.bounce_from_paddle(paddle, direction=-1)

        self.assertLess(ball.velocity.x, 0)
        self.assertGreater(ball.speed, previous_speed)
        self.assertLess(ball.rect.right, paddle.rect.left)


if __name__ == "__main__":
    unittest.main()
