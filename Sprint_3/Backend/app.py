from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request
from flask_cors import CORS

from Game.game import create_game
from Game.recorder import GameRecorder
from Game.replay import GameReplay

RECORDINGS_DIR = Path(__file__).parent / "recordings"
REPLAY_BLOCKED = "Not available while a replay is showing. Press New Game to play."

game = create_game("manual", 7, "english")
recorder = None        # GameRecorder while "Record game" is on, otherwise None
recording_path = None  # file the current recording is saved to
replay = None          # GameReplay while a recording is being replayed

app = Flask(__name__)
CORS(app) # lets the react frontend access the backend

def parse_size(raw):
    """Turn a raw input into an integer size. Anything that isn't plain digits is passed through untouched and board rejects it."""
    if isinstance(raw, str) and raw.isascii() and raw.isdigit():
        return int(raw)
    return raw

def save_recording():
    """Write the current recording to disk (called after every event)."""
    if recorder is not None:
        RECORDINGS_DIR.mkdir(exist_ok=True)
        recorder.save(recording_path)

def state():
    board = game.board
    return {
        "size": board.size,
        "boardType": game.board_type,
        "mode": game.mode,
        "board":[[board.get_cell(r, c).name.lower()
                   for c in range(board.size)]
                  for r in range(board.size)],
        "pegCount": board.peg_count(),
        "gameOver": game.is_game_over(),
        "result": game.get_result(),
        "recording": recorder is not None,
        "replay": None if replay is None else {
            "position": replay.position,
            "total": len(replay.events),
            "finished": not replay.has_next(),
        },
    }

@app.get("/api/state")
def get_state():
    return jsonify(state())

@app.post("/api/new-game")
def new_game():
    global game, recorder, recording_path, replay
    data = request.get_json(silent=True) or {}
    try:
        new = create_game(
            data.get("mode", "manual"),
            parse_size(data.get("size")),
            data.get("boardType"),
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    game = new
    replay = None
    recorder = None
    recording_path = None
    if data.get("record") is True:
        recorder = GameRecorder.for_game(game)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        recording_path = RECORDINGS_DIR / f"game_{stamp}.txt"
        save_recording()
    return jsonify(state())

@app.post("/api/move")
def move():
    if replay is not None:
        return jsonify({"error": REPLAY_BLOCKED}), 400
    if game.mode != "manual":
        return jsonify({"error": "Moves are made automatically in an automated game"}), 400
    data = request.get_json(silent=True) or {}
    keys = ["fromRow", "fromCol", "toRow", "toCol"]
    values = [data.get(key) for key in keys]
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in values):
        return jsonify({"error": "Move needs integer fromRow, fromCol, toRow, and toCol"}), 400
    valid = game.make_move(*values)
    if valid and recorder is not None:
        recorder.record_move(*values)
        save_recording()
    return jsonify({"valid": valid, **state()})

@app.post("/api/auto-move")
def auto_move():
    if replay is not None:
        return jsonify({"error": REPLAY_BLOCKED}), 400
    if game.mode != "automated":
        return jsonify({"error": "Auto-move is only available in an automated game"}), 400
    move = game.auto_move()
    if move is not None and recorder is not None:
        recorder.record_move(*move)
        save_recording()
    if move is not None:
        from_row, from_col, to_row, to_col = move
        move = {"fromRow": from_row, "fromCol": from_col,
                "toRow": to_row, "toCol": to_col}
    return jsonify({"move": move, **state()})

@app.post("/api/randomize")
def randomize():
    if replay is not None:
        return jsonify({"error": REPLAY_BLOCKED}), 400
    if game.mode != "manual":
        return jsonify({"error": "Randomize is only available in a manual game"}), 400
    if not game.randomize():
        return jsonify({"error": "The board can't be randomized right now"}), 400
    if recorder is not None:
        recorder.record_shuffle(game.board)
        save_recording()
    return jsonify(state())

@app.post("/api/replay/start")
def replay_start():
    global game, recorder, recording_path, replay
    files = sorted(RECORDINGS_DIR.glob("game_*.txt")) if RECORDINGS_DIR.exists() else []
    if not files:
        return jsonify({"error": "No recordings found. Play a game with Record game on first."}), 404
    try:
        new = GameReplay.load(files[-1])  # newest recording
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    replay = new
    game = replay.game
    recorder = None
    recording_path = None
    return jsonify(state())

@app.post("/api/replay/step")
def replay_step():
    if replay is None:
        return jsonify({"error": "No replay is running"}), 400
    try:
        event = replay.step()
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify({"event": event, **state()})

if __name__ == "__main__":
    app.run(debug=True)