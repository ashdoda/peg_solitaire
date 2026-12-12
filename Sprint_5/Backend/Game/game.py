from Game.board import (Board, CellState, EnglishBoard, DiamondBoard, HexagonBoard )
import random

from Game.solver import Solver

class Game:
    BOARD_TYPES = {
        "english": EnglishBoard,  
        "hexagon": HexagonBoard,
        "diamond": DiamondBoard
    }
    DIRECTIONS = [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (-2, 2), (2, -2), (2, 2)]  # Possible move directions (up, down, left, right, and diagonals)

    def __init__(self, size=7, board_type="english"):
        self.new_game(size, board_type)

    def new_game(self, size, board_type):
        if board_type not in self.BOARD_TYPES:
            raise ValueError(f"Invalid board type: {board_type}. Valid types are: {list(self.BOARD_TYPES.keys())}")
        board = self.BOARD_TYPES[board_type](size)
        self.board = board
        self.board_type = board_type

    def _is_valid_move(self, from_row, from_col, to_row, to_col):
        board = self.board
        if (to_row - from_row, to_col - from_col) not in self.DIRECTIONS:
            return False
        if board.get_cell(from_row, from_col) != CellState.PEG:
            return False
        if board.get_cell(to_row, to_col) != CellState.EMPTY:
            return False
        mid_row = (from_row + to_row) // 2
        mid_col = (from_col + to_col) // 2
        return board.get_cell(mid_row, mid_col) == CellState.PEG

    def make_move(self, from_row, from_col, to_row, to_col):
        if not self._is_valid_move(from_row, from_col, to_row, to_col):
            return False
        mid_row = (from_row + to_row) // 2
        mid_col = (from_col + to_col) // 2
        self.board.set_cell(from_row, from_col, CellState.EMPTY)
        self.board.set_cell(mid_row, mid_col, CellState.EMPTY)
        self.board.set_cell(to_row, to_col, CellState.PEG)
        return True

    def get_valid_moves(self):
        moves = []
        for row in range(self.board.size):
            for col in range(self.board.size):
                for d_row, d_col in self.DIRECTIONS:
                    to_row, to_col = row + d_row, col + d_col
                    if self._is_valid_move(row, col, to_row, to_col):
                        moves.append((row, col, to_row, to_col))
        return moves

    def has_valid_moves(self):
        return bool(self.get_valid_moves())

    def is_game_over(self):
        return not self.has_valid_moves()
    def get_result(self):
        if not self.is_game_over():
            return None
        pegs = self.board.peg_count()
        if pegs == 1:
            return "win"
        if pegs == 2:
            return "partial win"
        return "loss"


class ManualGame(Game):
    """Moves come from the player through make_move()."""
    mode = "manual"
    MAX_SHUFFLE_ATTEMPTS = 1000

    def randomize(self, rng=None):
        """Shuffle the pegs, retrying until a legal move exists.
        Return True on success. If the game is already over, or no playable
        shuffle is found, the board is left as it was and False is returned."""
        if self.is_game_over():
            return False
        rng = rng or random.Random()
        original = self.board.snapshot()
        for _ in range(self.MAX_SHUFFLE_ATTEMPTS):
            self.board.randomize(rng)
            if self.has_valid_moves():
                return True
        self.board.restore(original)
        return False


class AutomatedGame(Game):
    """The computer chooses the moves."""
    mode = "automated"

    SUPPORTS_SMART = True

    def __init__(self, size=7, board_type="english", rng=None, smart=False):
        self.rng = rng or random.Random()
        self.smart = smart
        self._plan = []
        super().__init__(size, board_type)

    def new_game(self, size, board_type):
        super().new_game(size, board_type)
        self._plan = []

    def auto_move(self):
        """Make one legal move. Return it, or None if the game is over.
        The move is random, or planned by the Solver when smart play is on."""
        moves = self.get_valid_moves()
        if not moves:
            return None
        move = self._smart_move(moves) if self.smart else self.rng.choice(moves)
        self.make_move(*move)
        return move

    def _smart_move(self, moves):
        if not self._plan or self._plan[0] not in moves:
            self._plan = Solver(self).plan(self.board)  # (re)plan from the current board
        if not self._plan:
            return self.rng.choice(moves)
        return self._plan.pop(0)


GAME_MODES = {
    "manual": ManualGame,
    "automated": AutomatedGame,
}

def create_game(mode, size, board_type, smart=False):
    """Build a game of the chosen mode, board size and board type.
    smart=True asks for planned (not random) computer moves, which only an automated game has."""
    if mode not in GAME_MODES:
        raise ValueError(f"Invalid game mode: {mode}. Valid modes are: {list(GAME_MODES.keys())}")
    game_class = GAME_MODES[mode]
    if not smart:
        return game_class(size, board_type)
    if not getattr(game_class, "SUPPORTS_SMART", False):
        raise ValueError("Smart play is only available in an automated game")
    return game_class(size, board_type, smart=True)