import unittest

import pygame

from starstrike.constants import BALL_RADIUS, HEIGHT, WIDTH, WINNING_SCORE
from starstrike.game import Game, GameState


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.font.init()

    def test_space_starts_match_and_final_point_sets_victory(self) -> None:
        game = Game()
        start_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)

        self.assertTrue(game.handle_event(start_event))
        self.assertIs(game.state, GameState.PLAYING)

        game.player_score = WINNING_SCORE - 1
        game.ball.position.update(WIDTH + BALL_RADIUS + 1, HEIGHT / 2)
        game.ball.velocity.update(1, 0)
        game.update(0)

        self.assertEqual(game.player_score, WINNING_SCORE)
        self.assertIs(game.state, GameState.VICTORY)

        game.draw(pygame.Surface((WIDTH, HEIGHT)))


if __name__ == "__main__":
    unittest.main()
