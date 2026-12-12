from datetime import datetime
from pathlib import Path

from Game.game import create_game
from Game.recorder import GameRecorder
from Game.replay import GameReplay

REPLAY_BLOCKED = "Not available while a replay is showing. Press New Game to play."


class GameSession:
    """Owns the game being played, its recording, and any replay in progress.

    Rule violations raise ValueError. A missing recording raises FileNotFoundError.
    """

    def __init__(self, recordings_dir):
        self.recordings_dir = Path(recordings_dir)
        self.game = create_game("manual", 7, "english")
        self.recorder = None
        self.recording_path = None
        self.replay = None

    def new_game(self, mode, size, board_type, record=False, smart=False):
        game = create_game(mode, size, board_type, smart=smart)  # raises before anything changes
        self.game = game
        self.replay = None
        self.recorder = None
        self.recording_path = None
        if record:
            self.recorder = GameRecorder.for_game(game)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            self.recording_path = self.recordings_dir / f"game_{stamp}.txt"
            self._save_recording()

    def play_move(self, from_row, from_col, to_row, to_col):
        """Make a player move. Return True if it was legal."""
        self._require_mode("manual", "Moves are made automatically in an automated game")
        valid = self.game.make_move(from_row, from_col, to_row, to_col)
        if valid and self.recorder is not None:
            self.recorder.record_move(from_row, from_col, to_row, to_col)
            self._save_recording()
        return valid

    def auto_move(self):
        """Make a computer move. Return it, or None if the game is over."""
        self._require_mode("automated", "Auto-move is only available in an automated game")
        move = self.game.auto_move()
        if move is not None and self.recorder is not None:
            self.recorder.record_move(*move)
            self._save_recording()
        return move

    def randomize(self):
        self._require_mode("manual", "Randomize is only available in a manual game")
        if not self.game.randomize():
            raise ValueError("The board can't be randomized right now")
        if self.recorder is not None:
            self.recorder.record_shuffle(self.game.board)
            self._save_recording()

    def start_replay(self):
        """Replay the newest recording."""
        files = sorted(self.recordings_dir.glob("game_*.txt")) if self.recordings_dir.exists() else []
        if not files:
            raise FileNotFoundError("No recordings found. Play a game with Record game on first.")
        replay = GameReplay.load(files[-1])  # raises ValueError for a damaged file
        self.replay = replay
        self.game = replay.game
        self.recorder = None
        self.recording_path = None

    def step_replay(self):
        """Apply the next recorded event. Return it, or None when the replay is finished."""
        if self.replay is None:
            raise ValueError("No replay is running")
        return self.replay.step()

    def state(self):
        board = self.game.board
        return {
            "size": board.size,
            "boardType": self.game.board_type,
            "mode": self.game.mode,
            "board": [[board.get_cell(r, c).name.lower() for c in range(board.size)]
                      for r in range(board.size)],
            "pegCount": board.peg_count(),
            "gameOver": self.game.is_game_over(),
            "result": self.game.get_result(),
            "recording": self.recorder is not None,
            "replay": None if self.replay is None else {
                "position": self.replay.position,
                "total": len(self.replay.events),
                "finished": not self.replay.has_next(),
            },
        }

    def _require_mode(self, mode, message):
        if self.replay is not None:
            raise ValueError(REPLAY_BLOCKED)
        if self.game.mode != mode:
            raise ValueError(message)

    def _save_recording(self):
        if self.recorder is not None:
            self.recordings_dir.mkdir(exist_ok=True)
            self.recorder.save(self.recording_path)
