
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
        self.events.append("SHUFFLE " + "/".join(board.to_rows()))

    def to_text(self):
        lines = [f"BOARD {self.board_type} {self.size}", f"MODE {self.mode}", *self.events]
        return "\n".join(lines) + "\n"

    def save(self, path):
        with open(path, "w", encoding="utf-8") as file:
            file.write(self.to_text())