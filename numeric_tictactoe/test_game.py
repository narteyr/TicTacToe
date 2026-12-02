"""Unit tests for the Numeric Tic-Tac-Toe game logic and bot.

Run with:  python -m unittest -v
"""

import copy
import random
import unittest

from game import (
    check_winner, is_board_full, is_draw, possible_moves,
    open_line_needs, score_move, move_suggestion,
)

E = None  # empty cell
ODD = [1, 3, 5, 7, 9]
EVEN = [2, 4, 6, 8]


def empty_board():
    return [[E] * 3 for _ in range(3)]


class TestWinLogic(unittest.TestCase):
    def test_empty_board_has_no_winner(self):
        self.assertIsNone(check_winner(empty_board()))

    def test_row_win(self):
        b = empty_board()
        b[1] = [2, 6, 7]
        self.assertEqual(check_winner(b), [(1, 0), (1, 1), (1, 2)])

    def test_column_win(self):
        b = empty_board()
        b[0][2], b[1][2], b[2][2] = 4, 3, 8
        self.assertEqual(check_winner(b), [(0, 2), (1, 2), (2, 2)])

    def test_diagonal_wins(self):
        b = empty_board()
        b[0][0], b[1][1], b[2][2] = 2, 5, 8
        self.assertEqual(check_winner(b), [(0, 0), (1, 1), (2, 2)])
        b = empty_board()
        b[0][2], b[1][1], b[2][0] = 6, 5, 4
        self.assertEqual(check_winner(b), [(0, 2), (1, 1), (2, 0)])

    def test_full_line_not_summing_to_15_is_not_a_win(self):
        b = empty_board()
        b[0] = [1, 2, 3]
        self.assertIsNone(check_winner(b))

    def test_partial_line_is_never_a_win(self):
        b = empty_board()
        b[0] = [6, 9, E]  # already 15, but only two cells
        self.assertIsNone(check_winner(b))

    def test_draw_on_full_board_without_win(self):
        b = [[1, 2, 3], [4, 5, 7], [6, 9, 8]]
        self.assertTrue(is_board_full(b))
        self.assertIsNone(check_winner(b))
        self.assertTrue(is_draw(b))

    def test_not_draw_when_board_has_empty_cells(self):
        b = empty_board()
        b[0] = [1, 2, 3]
        self.assertFalse(is_board_full(b))
        self.assertFalse(is_draw(b))


class TestBotHelpers(unittest.TestCase):
    def test_possible_moves_on_empty_board(self):
        moves = possible_moves(empty_board(), EVEN)
        self.assertEqual(len(moves), 9 * len(EVEN))

    def test_possible_moves_skip_filled_cells(self):
        b = empty_board()
        b[1][1] = 5
        moves = possible_moves(b, [2])
        self.assertEqual(len(moves), 8)
        self.assertNotIn((1, 1, 2), moves)

    def test_possible_moves_with_no_numbers_left(self):
        self.assertEqual(possible_moves(empty_board(), []), [])

    def test_open_line_needs(self):
        b = empty_board()
        b[0] = [1, E, 9]  # only row 0 has exactly one empty cell
        self.assertEqual(open_line_needs(b), [5])

    def test_score_move_leaves_board_unchanged(self):
        b = empty_board()
        b[0] = [1, E, 9]
        before = copy.deepcopy(b)
        score_move(b, (0, 1, 2), EVEN, [3, 5, 7])
        self.assertEqual(b, before)

    def test_score_values(self):
        b = empty_board()
        b[0] = [4, E, 5]
        self.assertEqual(score_move(b, (0, 1, 6), [2, 6, 8], ODD), 1000)  # wins

        b = empty_board()
        b[0][0] = 2
        # 2 + 4 in row 0 -> needs 9, which the opponent holds
        self.assertEqual(score_move(b, (0, 1, 4), [4, 6, 8], ODD), -100)


class TestMoveSuggestion(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def test_returns_none_without_numbers(self):
        self.assertIsNone(move_suggestion(empty_board(), [], ODD))

    def test_returns_none_on_full_board(self):
        b = [[1, 2, 3], [4, 5, 7], [6, 9, 8]]
        self.assertIsNone(move_suggestion(b, [2], [1]))

    def test_move_is_legal(self):
        b = empty_board()
        b[1][1] = 5
        r, c, n = move_suggestion(b, EVEN, [1, 3, 7, 9])
        self.assertIsNone(b[r][c])
        self.assertIn(n, EVEN)

    def test_takes_the_win(self):
        b = empty_board()
        b[0] = [4, E, 5]
        self.assertEqual(move_suggestion(b, [2, 6, 8], [1, 3, 7, 9]), (0, 1, 6))

    def test_blocks_opponent_threat(self):
        b = empty_board()
        b[0] = [1, E, 9]  # opponent needs 5 at (0, 1)
        for _ in range(20):
            r, c, _n = move_suggestion(b, EVEN, [3, 5, 7])
            self.assertEqual((r, c), (0, 1))

    def test_prefers_winning_over_blocking(self):
        b = empty_board()
        b[0] = [8, E, 1]  # bot wins with 6 at (0, 1) (or 4 at (1, 0) via column 0)
        b[2] = [3, E, 7]  # opponent would win with 5 at (2, 1)
        for _ in range(20):
            r, c, n = move_suggestion(b, [2, 4, 6], [5, 9])
            b[r][c] = n
            self.assertIsNotNone(check_winner(b), "bot should take a win, not block")
            b[r][c] = E

    def test_does_not_hand_opponent_a_win(self):
        # A 2 in the corner: any even number added to row 0, column 0 or the main
        # diagonal leaves an odd missing number, which the opponent holds.
        b = empty_board()
        b[0][0] = 2
        for _ in range(20):
            r, c, _n = move_suggestion(b, [4, 6, 8], ODD)
            self.assertIn((r, c), {(1, 2), (2, 1)})

    def test_does_not_mutate_board(self):
        b = empty_board()
        b[0] = [1, E, 9]
        before = copy.deepcopy(b)
        move_suggestion(b, EVEN, [3, 5, 7])
        self.assertEqual(b, before)


class TestFullGames(unittest.TestCase):
    def test_bot_vs_random_games_finish_with_legal_moves(self):
        rng = random.Random(42)
        random.seed(42)
        for _ in range(300):
            board = empty_board()
            available = {1: list(ODD), 2: list(EVEN)}
            player = 1
            while True:
                if player == 2:
                    move = move_suggestion(board, available[2], available[1])
                else:
                    move = rng.choice(possible_moves(board, available[1]))
                r, c, n = move
                self.assertIsNone(board[r][c])
                self.assertIn(n, available[player])
                board[r][c] = n
                available[player].remove(n)
                if check_winner(board) or is_board_full(board) or not available[3 - player]:
                    break
                player = 3 - player


if __name__ == "__main__":
    unittest.main()
