from Game.board import CellState

SYMBOLS = {CellState.INVALID: "x", CellState.EMPTY: ".", CellState.PEG: "o"}


class GameRecorder:
    """Collects the events of one game and writes them as a text recording."""

    def __init__(self, board_type, size, mode):
        self.board_type = board_type
        self.size = size
        self.mode = mode
        self.events = []

    @classmethod
    def for_game(cls, game):
        return cls(game.board_type, game.board.size, game.mode)

    def record_move(self, from_row, from_col, to_row, to_col):
        self.events.append(f"MOVE {from_row} {from_col} {to_row} {to_col}")

    def record_shuffle(self, board):
        rows = ["".join(SYMBOLS[board.get_cell(r, c)] for c in range(board.size))
                for r in range(board.size)]
        self.events.append("SHUFFLE " + "/".join(rows))

    def to_text(self):
        lines = [f"BOARD {self.board_type} {self.size}", f"MODE {self.mode}", *self.events]
        return "\n".join(lines) + "\n"

    def save(self, path):
        with open(path, "w", encoding="utf-8") as file:
            file.write(self.to_text())