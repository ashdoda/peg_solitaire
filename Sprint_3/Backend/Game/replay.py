from Game.board import CellState
from Game.game import create_game

SYMBOLS = {"x": CellState.INVALID, ".": CellState.EMPTY, "o": CellState.PEG}


class GameReplay:
    """Rebuilds a recorded game and applies its events one step at a time."""

    def __init__(self, board_type, size, mode, events):
        self.events = events
        self.position = 0
        self.game = create_game(mode, size, board_type)

    @classmethod
    def from_text(cls, text):
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        try:
            board_word, board_type, size = lines[0].split()
            mode_word, mode = lines[1].split()
            if board_word != "BOARD" or mode_word != "MODE":
                raise ValueError
            size = int(size)
        except (IndexError, ValueError):
            raise ValueError("Not a valid recording: missing BOARD and MODE header")
        events = [cls._parse_event(line) for line in lines[2:]]
        return cls(board_type, size, mode, events)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as file:
            return cls.from_text(file.read())

    @staticmethod
    def _parse_event(line):
        parts = line.split()
        if parts[0] == "MOVE" and len(parts) == 5:
            return ("MOVE", tuple(int(part) for part in parts[1:]))
        if parts[0] == "SHUFFLE" and len(parts) == 2:
            return ("SHUFFLE", parts[1].split("/"))
        raise ValueError(f"Unknown event in recording: {line}")

    def has_next(self):
        return self.position < len(self.events)

    def step(self):
        """Apply the next event. Return it, or None when the replay has finished."""
        if not self.has_next():
            return None
        kind, data = self.events[self.position]
        if kind == "MOVE":
            if not self.game.make_move(*data):
                raise ValueError(f"Recording has an illegal move at event {self.position + 1}")
        else:
            self._apply_shuffle(data)
        self.position += 1
        return (kind, data)

    def _apply_shuffle(self, rows):
        board = self.game.board
        if len(rows) != board.size or any(len(row) != board.size for row in rows):
            raise ValueError("Shuffle event does not match the board size")
        # check everything first so a bad event can't leave a half-changed board
        for r, row in enumerate(rows):
            for c, symbol in enumerate(row):
                off_board = board.get_cell(r, c) == CellState.INVALID
                if symbol not in SYMBOLS or (SYMBOLS[symbol] == CellState.INVALID) != off_board:
                    raise ValueError("Shuffle event does not match the board shape")
        for r, row in enumerate(rows):
            for c, symbol in enumerate(row):
                board.set_cell(r, c, SYMBOLS[symbol])