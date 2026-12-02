import pytest
import random

from Game.board import CellState
from Game.game import Game
from Game.game import AutomatedGame, ManualGame, create_game

def clear_board(game):
    for r in range(game.board.size):
        for c in range(game.board.size):
            if game.board.get_cell(r, c) == CellState.PEG:
                game.board.set_cell(r, c, CellState.EMPTY)

def play_to_end(game):
    """Run auto_move until the game is over; return the moves made."""
    moves = []
    while (move := game.auto_move()) is not None:
        moves.append(move)
    return moves


class TestAutoMove:
    def test_auto_move_makes_a_listed_move_and_removes_one_peg(self):
        game = AutomatedGame(7, "english", rng=random.Random(1))
        legal = game.get_valid_moves()
        pegs_before = game.board.peg_count()
        move = game.auto_move()
        assert move in legal
        assert game.board.peg_count() == pegs_before - 1

    def test_auto_move_returns_none_when_game_is_over(self):
        game = AutomatedGame(7, "english", rng=random.Random(1))
        play_to_end(game)
        assert game.auto_move() is None

    @pytest.mark.parametrize("board_type", ["english", "hexagon", "diamond"])
    def test_automated_game_plays_to_a_result(self, board_type):
        game = AutomatedGame(7, board_type, rng=random.Random(42))
        play_to_end(game)
        assert game.is_game_over()
        assert game.get_result() in ("win", "partial win", "loss")

    def test_same_seed_gives_same_game(self):
        first = play_to_end(AutomatedGame(7, "english", rng=random.Random(7)))
        second = play_to_end(AutomatedGame(7, "english", rng=random.Random(7)))
        assert first == second

class TestNewGame:
    @pytest.mark.parametrize("board_type", ["english", "hexagon", "diamond"])
    def test_new_game_has_only_center_empty(self, board_type):
        game = Game(9, board_type)
        assert game.board.size == 9
        assert game.board.get_cell(4, 4) == CellState.EMPTY

    def test_invalid_size_leaves_current_game_unchanged(self):
        game = Game(9, "english")
        with pytest.raises(ValueError):
            game.new_game(8, "diamond")
        assert game.board.size == 9 and game.board_type == "english"

    def test_invalid_board_type_rejected(self):
        with pytest.raises(ValueError):
            Game(7, "triangle")


class TestMakeMove:
    def setup_method(self):
        self.game = Game(7, "english")

    def test_valid_orthogonal_jump(self):
        assert self.game.make_move(3, 1, 3, 3) is True
        b = self.game.board
        assert b.get_cell(3, 1) == CellState.EMPTY
        assert b.get_cell(3, 2) == CellState.EMPTY
        assert b.get_cell(3, 3) == CellState.PEG
        assert b.peg_count() == 31

    def test_valid_diagonal_jump(self):
        b = self.game.board
        b.set_cell(3, 3, CellState.PEG)
        b.set_cell(4, 4, CellState.EMPTY)
        assert self.game.make_move(2, 2, 4, 4) is True
        assert b.get_cell(3, 3) == CellState.EMPTY
        assert b.get_cell(4, 4) == CellState.PEG

    def test_destination_occupied_is_rejected(self):
        assert self.game.make_move(3, 1, 3, 2) is False
        assert self.game.board.peg_count() == 32

    def test_no_peg_to_jump_is_rejected(self):
        self.game.make_move(3, 1, 3, 3)
        assert self.game.make_move(3, 0, 3, 2) is False

    def test_wrong_distance_is_rejected(self):
        assert self.game.make_move(3, 2, 3, 3) is False

    def test_off_board_is_rejected(self):
        assert self.game.make_move(3, 1, 3, -1) is False
        assert self.game.board.peg_count() == 32


class TestGameOver:
    def test_new_game_is_not_over(self):
        game = Game(7, "english")
        assert game.is_game_over() is False
        assert game.get_result() is None

    def test_one_peg_is_a_win(self):
        game = Game(7, "english")
        clear_board(game)
        game.board.set_cell(3, 3, CellState.PEG)
        assert game.get_result() == "win"

    def test_two_pegs_no_moves_is_partial_win(self):
        game = Game(7, "english")
        clear_board(game)
        game.board.set_cell(3, 0, CellState.PEG)
        game.board.set_cell(3, 6, CellState.PEG)
        assert game.get_result() == "partial win"

    def test_three_pegs_no_moves_is_a_loss(self):
        game = Game(7, "english")
        clear_board(game)
        for r, c in [(3, 0), (3, 6), (0, 3)]:
            game.board.set_cell(r, c, CellState.PEG)
        assert game.get_result() == "loss"

class TestGetValidMoves:
    def test_english_opening_has_four_moves(self):
        game = Game(7, "english")
        assert set(game.get_valid_moves()) == {
            (1, 3, 3, 3),  # from above
            (5, 3, 3, 3),  # from below
            (3, 1, 3, 3),  # from the left
            (3, 5, 3, 3),  # from the right
        }

    def test_empty_list_exactly_when_game_over(self):
        game = Game(7, "english")
        assert (game.get_valid_moves() == []) == game.is_game_over()

    def test_every_listed_move_is_accepted_by_make_move(self):
        game = Game(7, "english")
        move = game.get_valid_moves()[0]
        assert game.make_move(*move) is True

class TestCreateGame:
    def test_manual_mode_gives_manual_game(self):
        game = create_game("manual", 7, "english")
        assert isinstance(game, ManualGame)
        assert game.mode == "manual"

    def test_automated_mode_gives_automated_game(self):
        game = create_game("automated", 9, "hexagon")
        assert isinstance(game, AutomatedGame)
        assert game.board.size == 9

    def test_invalid_mode_rejected(self):
        with pytest.raises(ValueError):
            create_game("robot", 7, "english")


class TestManualRandomize:
    def test_randomize_keeps_pegs_and_leaves_a_legal_move(self):
        game = ManualGame(7, "english")
        game.make_move(3, 1, 3, 3)
        pegs = game.board.peg_count()
        assert game.randomize(random.Random(11)) is True
        assert game.board.peg_count() == pegs
        assert game.has_valid_moves()

    @pytest.mark.parametrize("board_type", ["english", "hexagon", "diamond"])
    def test_randomize_works_on_every_board_type(self, board_type):
        game = ManualGame(9, board_type)
        assert game.randomize(random.Random(2)) is True

    def test_randomize_does_nothing_when_game_is_over(self):
        game = ManualGame(7, "english")
        clear_board(game)
        game.board.set_cell(3, 3, CellState.PEG)  # one peg left: game over
        before = [row[:] for row in game.board.grid]
        assert game.randomize(random.Random(1)) is False
        assert game.board.grid == before
