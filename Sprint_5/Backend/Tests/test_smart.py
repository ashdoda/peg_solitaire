import random

import pytest

from Game.game import AutomatedGame, create_game


def play_to_end(game):
    moves = []
    while (move := game.auto_move()) is not None:
        moves.append(move)
    return moves


class TestSmartAutomatedGame:
    @pytest.mark.parametrize("board_type", ["english", "hexagon", "diamond"])
    def test_smart_game_solves_a_small_board(self, board_type):
        game = create_game("automated", 7, board_type, smart=True)
        play_to_end(game)
        assert game.get_result() == "win"

    def test_every_smart_move_is_legal(self):
        game = create_game("automated", 7, "english", smart=True)
        while game.get_valid_moves():
            legal = game.get_valid_moves()
            assert game.auto_move() in legal

    def test_smart_play_beats_random_play(self):
        smart = create_game("automated", 11, "diamond", smart=True)
        play_to_end(smart)
        random_left = []
        for seed in range(10):
            game = AutomatedGame(11, "diamond", rng=random.Random(seed))
            play_to_end(game)
            random_left.append(game.board.peg_count())
        assert smart.board.peg_count() < sum(random_left) / len(random_left)

    def test_a_new_board_discards_the_old_plan(self):
        game = create_game("automated", 7, "english", smart=True)
        game.auto_move()
        game.new_game(9, "diamond")
        play_to_end(game)
        assert game.is_game_over()

    def test_game_is_random_unless_smart_is_asked_for(self):
        assert create_game("automated", 7, "english").smart is False

    def test_manual_game_cannot_be_smart(self):
        with pytest.raises(ValueError):
            create_game("manual", 7, "english", smart=True)
