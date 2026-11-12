from flask import Flask, jsonify, request
from flask_cors import CORS

from Game.game import create_game

game = create_game("manual", 7, "english")

app = Flask(__name__)
CORS(app) # lets the react frontend access the backend

def parse_size(raw):
    """Turn a raw input into an integer size. Anything that isn't plain digits is passed through untouched and board rejects it."""
    if isinstance(raw, str) and raw.isascii() and raw.isdigit():
        return int(raw)
    return raw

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
        "result": game.get_result()
    }

@app.get("/api/state")
def get_state():
    return jsonify(state())

@app.post("/api/new-game")
def new_game():
    global game
    data = request.get_json(silent=True) or {}
    try:
        game = create_game(
            data.get("mode", "manual"),
            parse_size(data.get("size")),
            data.get("boardType"),
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify(state())

@app.post("/api/move")
def move():
    if game.mode != "manual":
        return jsonify({"error": "Moves are made automatically in an automated game"}), 400
    data = request.get_json(silent=True) or {}
    keys = ["fromRow", "fromCol", "toRow", "toCol"]
    values = [data.get(key) for key in keys]
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in values):
        return jsonify({"error": "Move needs integer fromRow, fromCol, toRow, and toCol"}), 400
    valid = game.make_move(*values)
    return jsonify({"valid": valid, **state()})

@app.post("/api/auto-move")
def auto_move():
    if game.mode != "automated":
        return jsonify({"error": "Auto-move is only available in an automated game"}), 400
    move = game.auto_move()
    if move is not None:
        from_row, from_col, to_row, to_col = move
        move = {"fromRow": from_row, "fromCol": from_col,
                "toRow": to_row, "toCol": to_col}
    return jsonify({"move": move, **state()})

if __name__ == "__main__":
    app.run(debug=True)