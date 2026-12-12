import { useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:5000/api";
const SERVER_DOWN = "Cannot reach the game server. Is the Flask backend running?";

const RESULT_TEXT = {
  win: "You win! Only one peg is left.",
  "partial win": "Partial win: two pegs left and no moves remain.",
  loss: "Game over: no more moves are possible.",
};

async function post(path, body) {
  const response = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return { ok: response.ok, data: await response.json() };
}

export default function App() {
  const [sizeText, setSizeText] = useState("7");
  const [boardType, setBoardType] = useState("english");
  const [mode, setMode] = useState("manual");
  const [autoPlaying, setAutoPlaying] = useState(false);
  const [record, setRecord] = useState(false);
  const [replayPlaying, setReplayPlaying] = useState(false);
  const [game, setGame] = useState(null);
  const [selected, setSelected] = useState(null);
  const [message, setMessage] = useState("");

  async function newGame(size, type, gameMode, recordGame) {
    setAutoPlaying(false);
    setReplayPlaying(false);
    try {
      const { ok, data } = await post("/new-game", {
        size,
        boardType: type,
        mode: gameMode,
        record: recordGame,
      });
      if (ok) {
        setGame(data);
        setSelected(null);
        setMessage("");
      } else {
        setMessage(data.error); // current board stays as it was
      }
    } catch {
      setMessage(SERVER_DOWN);
    }
  }

  // start with the defaults shown in the form: size 7, English
  useEffect(() => {
    newGame("7", "english", "manual", false);
  }, []);

  async function autoStep() {
    try {
      const { ok, data } = await post("/auto-move", {});
      if (!ok) {
        setMessage(data.error);
        setAutoPlaying(false);
        return;
      }
      setGame(data);
      if (data.gameOver || !data.move) setAutoPlaying(false);
    } catch {
      setMessage(SERVER_DOWN);
      setAutoPlaying(false);
    }
  }

  // while auto play is on, the computer makes one move every 400 ms
  useEffect(() => {
    if (!autoPlaying) return;
    const timer = setInterval(autoStep, 400);
    return () => clearInterval(timer);
  }, [autoPlaying]);

  async function startReplay() {
    setAutoPlaying(false);
    try {
      const { ok, data } = await post("/replay/start", {});
      if (ok) {
        setGame(data);
        setSelected(null);
        setMessage("");
        setReplayPlaying(true);
      } else {
        setMessage(data.error);
      }
    } catch {
      setMessage(SERVER_DOWN);
    }
  }

  async function replayStep() {
    try {
      const { ok, data } = await post("/replay/step", {});
      if (!ok) {
        setMessage(data.error);
        setReplayPlaying(false);
        return;
      }
      setGame(data);
      if (data.replay.finished) setReplayPlaying(false);
    } catch {
      setMessage(SERVER_DOWN);
      setReplayPlaying(false);
    }
  }

  // while a replay is playing, one recorded event is shown every 400 ms
  useEffect(() => {
    if (!replayPlaying) return;
    const timer = setInterval(replayStep, 400);
    return () => clearInterval(timer);
  }, [replayPlaying]);

  async function randomize() {
    try {
      const { ok, data } = await post("/randomize", {});
      if (ok) {
        setGame(data);
        setSelected(null);
        setMessage("");
      } else {
        setMessage(data.error);
      }
    } catch {
      setMessage(SERVER_DOWN);
    }
  }

  async function handleCellClick(row, col) {
    if (!game || game.gameOver || game.replay || game.mode === "automated") return;
    const cell = game.board[row][col];

    if (cell === "peg") {
      const same = selected && selected.row === row && selected.col === col;
      setSelected(same ? null : { row, col });
      setMessage("");
      return;
    }
    if (!selected) return;

    // a peg is selected and the player clicked a hole or a spot off the board
    try {
      const { data } = await post("/move", {
        fromRow: selected.row,
        fromCol: selected.col,
        toRow: row,
        toCol: col,
      });
      if (data.board) setGame(data);
      setMessage(data.valid ? "" : "Invalid move.");
    } catch {
      setMessage(SERVER_DOWN);
    }
    setSelected(null);
  }

  const cellPx = game ? Math.floor(Math.min(36, 520 / game.size)) : 36;

  return (
    <div className="app">
      <h1>Peg Solitaire</h1>
      <div className="layout">
        <div className="left-column">
        <fieldset className="options">
          <legend>Board Type</legend>
          {["english", "hexagon", "diamond"].map((type) => (
            <label key={type}>
              <input
                type="radio"
                name="boardType"
                value={type}
                checked={boardType === type}
                onChange={() => setBoardType(type)}
              />
              {type[0].toUpperCase() + type.slice(1)}
            </label>
          ))}
        </fieldset>

        <fieldset className="options">
          <legend>Game Mode</legend>
          {["manual", "automated"].map((m) => (
            <label key={m}>
              <input
                type="radio"
                name="gameMode"
                value={m}
                checked={mode === m}
                onChange={() => setMode(m)}
              />
              {m[0].toUpperCase() + m.slice(1)}
            </label>
          ))}
        </fieldset>
        </div>

        <div className="board-area">
          {game && (
            <div
              className="board"
              style={{ gridTemplateColumns: `repeat(${game.size}, ${cellPx}px)` }}
            >
              {game.board.map((cells, row) =>
                cells.map((cell, col) => {
                  const isSelected =
                    selected && selected.row === row && selected.col === col;
                  return (
                    <button
                      key={`${row}-${col}`}
                      className={`cell ${cell}${isSelected ? " selected" : ""}`}
                      style={{ width: cellPx, height: cellPx }}
                      onClick={() => handleCellClick(row, col)}
                      aria-label={`row ${row} column ${col} ${cell}`}
                    />
                  );
                })
              )}
            </div>
          )}
          {game && <p>Pegs left: {game.pegCount}</p>}
          {game && game.recording && <p>Recording this game</p>}
          {game && game.replay && (
            <p>
              Replay: event {game.replay.position} of {game.replay.total}
              {game.replay.finished ? " (finished)" : ""}
            </p>
          )}
          {message && <p className="error" role="alert">{message}</p>}
          {game && game.gameOver && (
            <p className="banner">{RESULT_TEXT[game.result]} Press New Game to play again.</p>
          )}
        </div>

        <div className="controls">
          <label>
            Board size
            <input
              type="text"
              value={sizeText}
              onChange={(e) => setSizeText(e.target.value)}
            />
          </label>
          <label>
            <input
              type="checkbox"
              checked={record}
              onChange={(e) => setRecord(e.target.checked)}
            />
            Record game
          </label>
          <small>Press New Game to start a recorded game.</small>
          <button onClick={() => newGame(sizeText, boardType, mode, record)}>New Game</button>
          <button onClick={startReplay}>Replay</button>
          {game && game.replay && (
            <button
              onClick={() => setReplayPlaying(!replayPlaying)}
              disabled={game.replay.finished}
            >
              {replayPlaying ? "Pause" : "Resume"}
            </button>
          )}
          {game && !game.replay && game.mode === "manual" && (
            <button onClick={randomize} disabled={game.gameOver}>
              Randomize
            </button>
          )}
          {game && !game.replay && game.mode === "automated" && (
            <button
              onClick={() => setAutoPlaying(!autoPlaying)}
              disabled={game.gameOver}
            >
              {autoPlaying ? "Pause" : "Autoplay"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}