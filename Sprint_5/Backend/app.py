from pathlib import Path

from flask import Flask, jsonify, request
from flask_cors import CORS

from Game.session import GameSession

RECORDINGS_DIR = Path(__file__).parent / "recordings"

app = Flask(__name__)
CORS(app) # lets the react frontend access the backend

session = GameSession(RECORDINGS_DIR)

def parse_size(raw):
    """Turn a raw input into an integer size. Anything that isn't plain digits is passed through untouched and board rejects it."""
    if isinstance(raw, str) and raw.isascii() and raw.isdigit():
        return int(raw)
    return raw

def error(message, status=400):
    return jsonify({"error": message}), status

@app.get("/api/state")
def get_state():
    return jsonify(session.state())

@app.post("/api/new-game")
def new_game():
    data = request.get_json(silent=True) or {}
    try:
        session.new_game(
            data.get("mode", "manual"),
            parse_size(data.get("size")),
            data.get("boardType"),
            record=data.get("record") is True,
            smart=data.get("smart") is True,
        )
    except ValueError as problem:
        return error(str(problem))
    return jsonify(session.state())

@app.post("/api/move")
def move():
    data = request.get_json(silent=True) or {}
    keys = ["fromRow", "fromCol", "toRow", "toCol"]
    values = [data.get(key) for key in keys]
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in values):
        return error("Move needs integer fromRow, fromCol, toRow, and toCol")
    try:
        valid = session.play_move(*values)
    except ValueError as problem:
        return error(str(problem))
    return jsonify({"valid": valid, **session.state()})

@app.post("/api/auto-move")
def auto_move():
    try:
        move = session.auto_move()
    except ValueError as problem:
        return error(str(problem))
    if move is not None:
        from_row, from_col, to_row, to_col = move
        move = {"fromRow": from_row, "fromCol": from_col,
                "toRow": to_row, "toCol": to_col}
    return jsonify({"move": move, **session.state()})

@app.post("/api/randomize")
def randomize():
    try:
        session.randomize()
    except ValueError as problem:
        return error(str(problem))
    return jsonify(session.state())

@app.post("/api/replay/start")
def replay_start():
    try:
        session.start_replay()
    except FileNotFoundError as problem:
        return error(str(problem), 404)
    except ValueError as problem:
        return error(str(problem))
    return jsonify(session.state())

@app.post("/api/replay/step")
def replay_step():
    try:
        event = session.step_replay()
    except ValueError as problem:
        return error(str(problem))
    return jsonify({"event": event, **session.state()})

if __name__ == "__main__":
    app.run(debug=True)
