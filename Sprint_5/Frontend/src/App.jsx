import { useEffect, useRef, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:5000/api";
const SERVER_DOWN = "Cannot reach the game server. Is the Flask backend running?";

const AGAIN_TEXT = "Press New Game to play again!";

// the computer is "Clanker" in an automated game
function bannerText(game) {
  const who = game.mode === "automated" ? "Clanker" : "You";
  if (game.result === "win") return `🎉🎉${who} Won🎉🎉\n${AGAIN_TEXT}`;
  if (game.result === "partial win") return `🎉🎉 ${who} 80% Won 🎉🎉\n${AGAIN_TEXT}`;
  if (game.mode === "automated") return `😭😭Clanker Loses! 😭😭\n${AGAIN_TEXT}`;
  return `😭😭You Lose 😭😭\n${AGAIN_TEXT}`;
}
const RESET_AFTER_MS = 10000;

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
  const [smart, setSmart] = useState(false); // Smart Clanker: planned moves instead of random
  const [autoPlaying, setAutoPlaying] = useState(false);
  const [record, setRecord] = useState(false);
  const [replayPlaying, setReplayPlaying] = useState(false);
  const [game, setGame] = useState(null);
  const [selected, setSelected] = useState(null);
  const [message, setMessage] = useState("");
  const [view, setView] = useState({ w: window.innerWidth, h: window.innerHeight });
  const [ready, setReady] = useState(false);
  const [moved, setMoved] = useState(false); // has this game been played yet?
  const [mouse, setMouse] = useState({ x: 0, y: 0 });

  async function newGame(size, type, gameMode, recordGame, announce = false, smartPlay = false) {
    setAutoPlaying(false);
    setReplayPlaying(false);
    try {
      const { ok, data } = await post("/new-game", {
        size,
        boardType: type,
        mode: gameMode,
        record: recordGame,
        smart: gameMode === "automated" && smartPlay,
      });
      if (ok) {
        setGame(data);
        setSelected(null);
        setMessage("");
        setMoved(false);
        if (announce) setReady(true);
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

  // ten seconds after a game ends with no New Game press, go back to the default board
  const gameOver = !!game && game.gameOver && !game.replay;
  useEffect(() => {
    if (!gameOver) return;
    const timer = setTimeout(() => {
      setSizeText("7");
      setBoardType("english");
      setMode("manual");
      setSmart(false);
      setRecord(false);
      newGame("7", "english", "manual", false);
    }, RESET_AFTER_MS);
    return () => clearTimeout(timer);
  }, [gameOver]);

  // the "ready to play" banner goes away after two seconds
  useEffect(() => {
    if (!ready) return;
    const timer = setTimeout(() => setReady(false), 2000);
    return () => clearTimeout(timer);
  }, [ready]);

  const stepping = useRef(false); // planning the first smart move can take a moment

  async function autoStep() {
    if (stepping.current) return;
    stepping.current = true;
    try {
      const { ok, data } = await post("/auto-move", {});
      if (!ok) {
        setMessage(data.error);
        setAutoPlaying(false);
        return;
      }
      setGame(data);
      setMoved(true);
      if (data.gameOver || !data.move) setAutoPlaying(false);
    } catch {
      setMessage(SERVER_DOWN);
      setAutoPlaying(false);
    } finally {
      stepping.current = false;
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
        setMoved(true);
        setSelected(null);
        setMessage("");
      } else {
        setMessage(data.error);
      }
    } catch {
      setMessage(SERVER_DOWN);
    }
  }

  useEffect(() => {
    const onResize = () => setView({ w: window.innerWidth, h: window.innerHeight });
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  // while a peg is picked up, it follows the mouse
  useEffect(() => {
    if (!selected) return;
    const onMove = (e) => setMouse({ x: e.clientX, y: e.clientY });
    window.addEventListener("mousemove", onMove);
    return () => window.removeEventListener("mousemove", onMove);
  }, [selected]);

  // switching mode starts a matching new game right away unless a game is being played
  function changeMode(m) {
    setMode(m);
    if (game && !game.replay && (game.gameOver || !moved)) {
      newGame(sizeText, boardType, m, record, false, smart);
    }
  }

  function changeSmart(on) {
    setSmart(on);
    if (game && !game.replay && mode === "automated" && (game.gameOver || !moved)) {
      newGame(sizeText, boardType, mode, record, false, on);
    }
  }

  async function handleCellClick(row, col, e) {
    if (!game || game.gameOver || game.replay || game.mode === "automated") return;
    const cell = game.board[row][col];

    if (cell === "peg") {
      const same = selected && selected.row === row && selected.col === col;
      if (!same) setMouse({ x: e.clientX, y: e.clientY });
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
      if (data.valid) setMoved(true);
      setMessage(data.valid ? "" : "Invalid move.");
    } catch {
      setMessage(SERVER_DOWN);
    }
    setSelected(null);
  }

  // size the cells so the whole page fits the window with no scrolling
  const reservedPx = 280 + (game && game.mode === "automated" ? 90 : 0); // 90 = room for the banner under the board
  const sideColumnPx = view.w >= 1000 ? 200 : 140;
  const boardWidthPx = Math.min(view.w - 20, 992) - 32 - 2 * sideColumnPx - 48; // page - padding - side columns - gaps
  const gapsPx = game ? (game.size - 1) * 2 + 4 : 0;
  const fitHeight = game ? Math.floor((view.h - reservedPx - gapsPx) / game.size) : 36;
  const fitWidth = game ? Math.floor((boardWidthPx - gapsPx) / game.size) : 36;
  const cellPx = game ? Math.max(8, Math.min(36, Math.floor(520 / game.size), fitHeight, fitWidth)) : 36;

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
                onChange={() => changeMode(m)}
              />
              {m === "automated" ? "Clanker Mode" : "Manual"}
            </label>
          ))}
          {mode === "automated" && (
            <label>
              <input
                type="checkbox"
                checked={smart}
                onChange={(e) => changeSmart(e.target.checked)}
              />
              Smart Clanker
            </label>
          )}
        </fieldset>
        </div>

        <div className="board-area">
          {game && (
            <div className="board-wrapper">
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
                      onClick={(e) => handleCellClick(row, col, e)}
                      aria-label={`row ${row} column ${col} ${cell}`}
                    />
                  );
                })
              )}
            </div>
            {gameOver && (
              <div
                className={`result-banner ${game.result === "loss" ? "lost" : "won"}${
                  game.mode === "automated" ? " below" : ""
                }`}
              >
                {bannerText(game)}
              </div>
            )}
            </div>
          )}
          {selected && (
            <div
              className="held-peg"
              style={{ left: mouse.x, top: mouse.y, width: cellPx * 0.7, height: cellPx * 0.7 }}
            />
          )}
          {game && <p>Pegs left: {game.pegCount}</p>}
          {game && game.recording && <p>Recording this game</p>}
          {game && game.replay && (
            <p>
              Replay: event {game.replay.position} of {game.replay.total}
              {game.replay.finished ? " (finished)" : ""}
            </p>
          )}
          {ready && <p className="banner">Ready to play!</p>}
          {message && <p className="error" role="alert">{message}</p>}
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
          <button onClick={() => newGame(sizeText, boardType, mode, record, true, smart)}>New Game</button>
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
              {autoPlaying ? "Pause" : "Activate Clanker"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}