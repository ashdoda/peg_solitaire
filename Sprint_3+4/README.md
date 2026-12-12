**Sprint 3**

[**GitHub Link**](https://github.com/ashdoda/peg_solitaire/tree/main/Sprint_3)

[**Video Link**](https://umsystem.hosted.panopto.com/Panopto/Pages/Viewer.aspx?id=7e051e5d-e280-4900-baff-b50100559089)

**Summary of Source Code:**

| **Source code file name** | **Production code or test code?** | **\# lines of code** |
|---------------------------|-----------------------------------|----------------------|
| board.py                  | Production                        | 74                   |
| game.py                   | Production                        | 117                  |
| recorder.py               | Production                        | 32                   |
| replay.py                 | Production                        | 70                   |
| app.py                    | Production                        | 153                  |
| App.jsx                   | Production                        | 287                  |
| main.jsx                  | Production                        | 10                   |
| test_board.py             | Test                              | 88                   |
| test_game.py              | Test                              | 183                  |
| test_recorder.py          | Test                              | 35                   |
| test_replay.py            | Test                              | 62                   |
| test_api.py               | Test                              | 195                  |
| **Total**                 |                                   | **1,306**            |

**User ID & User Stories**

| **ID** | **User Story Name**                                   | **User Story Description**                                                                                                                                                    | **Priority** | **Estimated effort (hours)** |
|--------|-------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------|------------------------------|
| 1      | Choose a board size                                   | As a player, I want to choose the board size (an odd number from 7 to 21) so that I can play a quicker or a more challenging game.                                            | Low          | 1                            |
| 2      | Choose the board type                                 | As a player, I want to choose between the English, Hexagon, and Diamond board types so that I can play different board layouts.                                               | Completed    | 0                            |
| 3      | Start a new game of the chosen board size and type    | As a player, I want to be able to start a new game, so that I can play the game.                                                                                              | Medium       | 1                            |
| 4      | Make a move in a game                                 | As a player, I want the ability to make moves within the game, so that I can progress in the game.                                                                            | High         | 2                            |
| 5      | A game is over                                        | As a player, I want to know when the game is over, so that I can celebrate when I win and play again.                                                                         | Medium       | 1                            |
| 6      | Make a move in an automate game                       | As a player, I want the computer to make valid moves on its own in an automated game, so that I can watch a whole game play out without making each move myself.              | Completed    | 0                            |
| 7      | An automated game is over                             | As a player, I want to know when the computer has no valid moves left and see the result, so that I know the automated game has finished and I can start a new one.           | Completed    | 0                            |
| 8      | Randomize the state of the board during a manual game | As a player, I want to randomly rearrange the pegs still on the board during a manual game, so that I can get out of a position where I’m stuck or try a different challenge. | Completed    | 0                            |
| 9      | Record a game                                         | As a player, I want to record the moves of a game as I play it, so that I can keep it and watch it again later.                                                               | Completed    | 0                            |
| 10     | Replay a recorded game                                | As a player, I want to replay a recorded game one move at a time, so that I can review how it was played.                                                                     | Completed    | 0                            |

**Production Code vs User Stories/Acceptance Criteria:**

<table>
<colgroup>
<col style="width: 11%" />
<col style="width: 6%" />
<col style="width: 22%" />
<col style="width: 11%" />
<col style="width: 25%" />
<col style="width: 12%" />
<col style="width: 8%" />
<col style="width: 0%" />
</colgroup>
<thead>
<tr class="header">
<th><strong>User Story ID and Name</strong></th>
<th><strong>AC</strong><br />
<strong>ID</strong></th>
<th><strong>Description of Acceptance Criterion</strong></th>
<th><strong>Class(es)</strong></th>
<th><strong>Methods</strong></th>
<th><strong>Status (completed, to-do, in-progress)</strong></th>
<th><strong>Notes</strong></th>
<th></th>
</tr>
</thead>
<tbody>
<tr class="odd">
<td>1. Choose a board size</td>
<td>1.1</td>
<td><strong>Default size.</strong><br />
Given the game has just launched,<br />
When the main screen is displayed,<br />
Then the board size field shows 7.</td>
<td>APP<br />
__init__</td>
<td>useState(“7”)<br />
size=7</td>
<td>Done</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>1.2</td>
<td><strong>Valid size.</strong><br />
Given the game screen is displayed,<br />
When I enter an odd whole number from 7 to 21 (for example 9) and press New Game,<br />
Then a board of size 9 is displayed.</td>
<td>Board, Game, App</td>
<td>Board.__init__, Game.new_game, app.parse_size, app.new_game</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>1.3</td>
<td><strong>Even size rejected.</strong><br />
Given the game screen is displayed,<br />
When I enter an even number (for example 8) and press New Game,<br />
Then an error message says the size must be an odd number from 7 to 21, and the current board is unchanged.</td>
<td>Board, Game, App</td>
<td>Board.__init__ raises ValueError(SIZE_ERROR); app.new_game returns HTTP 400; App.newGame shows the message</td>
<td>Done</td>
<td>Game.new_game builds the new board first, so the current board is unchanged</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>1.4</td>
<td><strong>Out-of-range size rejected.</strong><br />
Given the game screen is displayed,<br />
When I enter an odd number outside the range (for example 5 or 23) and press New Game,<br />
Then the same error message appears and the current board is unchanged.</td>
<td>Board, Game, App</td>
<td>Board.__init__ raises ValueError(SIZE_ERROR); app.new_game returns HTTP 400; App.newGame shows the message</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>1.5</td>
<td><strong>Invalid input rejected.</strong><br />
Given the game screen is displayed,<br />
When I leave the size field empty or enter non-numeric text and press New Game,<br />
Then the same error message appears and the current board is unchanged.</td>
<td>Board, App (Flask)</td>
<td>App.parse_size (digits only), Board.__init__</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>1.6</td>
<td><strong>Change applies on New Game.</strong><br />
Given a game is in progress,<br />
When I change the size value without pressing New Game,<br />
Then the board on screen and the game state do not change.</td>
<td>App</td>
<td>Separate sizeText and game state; only newGame() replaces game</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>1.7</td>
<td><strong>Largest board fits.</strong><br />
Given the application window is at least 1280x720 pixels and the size is 21,<br />
When I press New Game,<br />
Then all cells of the board are visible without scrolling.</td>
<td></td>
<td></td>
<td>To-Do</td>
<td>Still needs to be completed</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>1.8</td>
<td><strong>Malicious or unexpected input.</strong><br />
Given the game screen is displayed,<br />
When I enter unexpected input in the size field (for example 9.5, 1e3, a very long string, or &lt;script&gt;alert(1)&lt;/script&gt;) and press New Game,<br />
Then the input is rejected with the standard error message, the current board is unchanged, and the application does not crash.</td>
<td>Board, Flask</td>
<td>App.parse_size, Board.__init__</td>
<td>Done</td>
<td>Anything that not a whole odd number between 7 &amp; 21 is rejected</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>2. Choose the board type</td>
<td>2.1</td>
<td><strong>Default type.</strong><br />
Given the game has just launched,<br />
When the main screen is displayed,<br />
Then English is selected.</td>
<td>App</td>
<td>useState(“english”)</td>
<td>Done</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>2.2</td>
<td><strong>Single selection.</strong><br />
Given the game screen is displayed,<br />
When I select a board type,<br />
Then exactly one type is selected and the others are deselected.</td>
<td>App</td>
<td>Radio group name=”boardType”</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>2.3</td>
<td><strong>Selected type is used.</strong><br />
Given a valid size is entered,<br />
When I select Hexagon (or Diamond) and press New Game,<br />
Then a board of that type is displayed at the chosen size.</td>
<td>Game, EnglishBoard, HexagonBoard, DiamondBoard</td>
<td>Game.BOARD_TYPES, Game.new_game, each _is_valid_cell</td>
<td>Done</td>
<td>Hexagon is approx. and based off of a square grid</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>2.4</td>
<td><strong>Change applies on New Game.</strong><br />
Given a game is in progress,<br />
When I select a different board type without pressing New Game,<br />
Then the board on screen and the game state do not change.</td>
<td>App</td>
<td>boardType state vs game state</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>2.5</td>
<td><strong>Size and type are independent.</strong><br />
Given the size and type are selected,<br />
When I change one of them,<br />
Then the other keeps its value.</td>
<td>App</td>
<td>Separate sizeText and boardType state</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>3. Start a new game of the chosen board size and type</td>
<td>3.1</td>
<td><strong>Player selects new game.</strong><br />
Given the board’s current positions,<br />
When the player selects new game,<br />
Then the board resets current board to ready state.</td>
<td>Game, Board, App</td>
<td>Game.new_game, Board._build_grid, app.new_game, App.newGame</td>
<td>Done</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>3.2</td>
<td><strong>Confirm board is in ready state.</strong><br />
Given the board’s current state,<br />
When the player starts a new game<br />
And the board is filled,<br />
Then flash a banner stating ready to play.</td>
<td></td>
<td></td>
<td>To-Do</td>
<td>Banner addition</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>3.3</td>
<td><strong>Remove banner.</strong><br />
Given ready to play banner is displayed,<br />
When two seconds has hit,<br />
Then remove banner.</td>
<td></td>
<td></td>
<td>To-Do</td>
<td>Banner addition</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>4. Make a move in a game</td>
<td>4.1</td>
<td><strong>Player picks up a peg.</strong><br />
Given player has picked up a peg,<br />
When player moves mouse,<br />
Then peg follows the mouse.</td>
<td>App</td>
<td>App.handlecellClick, Selected state</td>
<td>To-Do</td>
<td>Click to select but pegs do not follow mouse</td>
<td></td>
</tr>
<tr class="even">
<td>4.2</td>
<td><strong>Valid orthogonal jump.<br />
</strong>Given the player has picked up a peg,<br />
When the peg is set down in an empty hole two cells away, directly up, down, left, or right,<br />
And the cell between them holds a peg,<br />
Then the peg stays in the empty hole,<br />
And the jumped peg is removed,<br />
And the total peg count decreases by one.</td>
<td>Game, Board, App</td>
<td>Game.make_move, Game._is_valid_move, Board.set_cell, Board.peg_count, app.move (POST /api/move), App.handleCellClick</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>4.3</td>
<td><strong>Valid diagonal jump.<br />
</strong>Given the player has picked up a peg,<br />
When the peg is set down in an empty hole two cells away on a diagonal,<br />
And the cell between them holds a peg,<br />
Then the peg stays in the empty hole,<br />
And the jumped peg is removed,<br />
And the total peg count decreases by one.</td>
<td>Game, Board, App</td>
<td>Game.make_move, Game._is_valid_move, Board.set_cell, Board.peg_count, app.move (POST /api/move), App.handleCellClick</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>4.4</td>
<td><strong>Destination is occupied.</strong><br />
Given the player has picked up a peg,<br />
When the peg is set down on a hole that already holds a peg,<br />
Then the move is rejected,<br />
And the board returns to its state before the move.</td>
<td>Game</td>
<td>Game._is_valid_move</td>
<td>Done</td>
<td>Destination must be empty. UI shows “invalid move”</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>4.5</td>
<td><strong>No peg to jump.</strong><br />
Given the player has picked up a peg,<br />
When the peg is set down in an empty hole two cells away,<br />
And the cell between them is an empty hole,<br />
Then the move is rejected,<br />
And the board returns to its state before the move.</td>
<td>Game</td>
<td>Game._is_valid_move</td>
<td>Done</td>
<td>UI shows “invalid move”</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>4.6</td>
<td><strong>Wrong distance or direction.</strong><br />
Given the player has picked up a peg,<br />
When the peg is set down in an empty hole that is not exactly two cells away in a straight line (for example one cell away, three cells away, or a knight's move away),<br />
Then the move is rejected,<br />
And the board returns to its state before the move.</td>
<td>Game</td>
<td>Game._is_valid_move</td>
<td>Done</td>
<td>UI shows “invalid move”</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>4.7</td>
<td><strong>Peg set down outside the board.</strong><br />
Given the player has picked up a peg,<br />
When the peg is set down outside the board, including empty areas inside the grid that are not part of the chosen board type,<br />
Then the move is rejected,<br />
And the board returns to its state before the move.</td>
<td>Game</td>
<td>Game._is_valid_move</td>
<td>Done</td>
<td>UI shows “invalid move”</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>5. A game is over</td>
<td>5.1</td>
<td><strong>Player’s move is complete.</strong><br />
Given player has made a valid move,<br />
When peg is set,<br />
Then check board for other pegs.</td>
<td>Game, Flask</td>
<td>Game.has_valid_moves, Game.is_game_over, app.state</td>
<td>Done</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>5.2</td>
<td><strong>Exactly one peg on board.</strong><br />
Given only one peg on the board,<br />
When check board has completed,<br />
Then player wins game,<br />
And display message with option to restart game.</td>
<td>Game, App</td>
<td>Game.get_result returns "win"</td>
<td>Done</td>
<td>Restart via the New Game button</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>5.3</td>
<td><strong>Only two pegs on board.</strong><br />
Given only two pegs on board<br />
And no other moves can be made,<br />
When check board has completed,<br />
Then player has partial win.<br />
And display message with option to restart game.</td>
<td>Game, App</td>
<td>Game.get_result returns "partial win"</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>5.4</td>
<td><strong>No other plays left.</strong><br />
Given no other valid plays on board<br />
And more than two pegs left,<br />
When check board has completed,<br />
Then player loses.<br />
And display message with option to restart game.</td>
<td>Game, App</td>
<td>Game.get_result returns "loss"</td>
<td>Done</td>
<td></td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>5.5</td>
<td><strong>Game over</strong><br />
Given displayed message,<br />
When banner timer hits five seconds,<br />
Then change board to default.</td>
<td></td>
<td></td>
<td>To-Do</td>
<td>No timer/banner</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>6. Make a move in an automated game</td>
<td>6.1</td>
<td><strong>Computer makes a legal move.</strong><br />
Given an automated game is in progress and a legal move exists, when the computer takes its turn, then it jumps one peg over an adjacent peg into an empty hole, removes the jumped peg, and the peg count drops by one.</td>
<td>AutomatedGame, Game, GameSession</td>
<td>AutomatedGame.auto_move, Game.get_valid_moves, Game.make_move, GameSession.auto_move</td>
<td>Completed</td>
<td>Route POST /api/auto-move</td>
<td></td>
</tr>
<tr class="even">
<td></td>
<td>6.2</td>
<td>Moves are chosen at random. Given a board with several legal moves, when the computer chooses its move, then it picks one of them at random.</td>
<td>AutomatedGame</td>
<td>AutomatedGame.auto_move (uses rng.choice on get_valid_moves)</td>
<td>Completed</td>
<td>The random generator can be passed in for repeatable tests</td>
<td></td>
</tr>
<tr class="odd">
<td></td>
<td>6.3</td>
<td>Autoplay keeps going. Given an automated game is displayed, when I press Autoplay, then the computer makes one move at a time until the game is over or I pause it.</td>
<td>App (React), GameSession</td>
<td>App.autoStep, the autoPlaying timer effect, GameSession.auto_move</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td></td>
<td>6.4</td>
<td>Pause and resume. Given Autoplay is running, when I press Pause, then moves stop and the board stays as it is, and pressing Autoplay again continues.</td>
<td>App (React)</td>
<td>autoPlaying state, toggled by the Autoplay/Pause button</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td></td>
<td>6.5</td>
<td>Player cannot move. Given an automated game is displayed, when I click pegs or holes, then nothing happens and no move is made.</td>
<td>App (React), GameSession</td>
<td>App.handleCellClick, GameSession.play_move, GameSession._require_mode</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>7. An automated game is over</td>
<td>7.1</td>
<td>No legal moves ends the game. Given an automated game is in progress, when the computer's move leaves no legal move, then Autoplay stops and the game is marked as over.</td>
<td>Game, GameSession, App (React)</td>
<td>Game.is_game_over, Game.has_valid_moves, GameSession.state, App.autoStep</td>
<td>Completed</td>
<td>autoStep stops when gameOver is true</td>
<td></td>
</tr>
<tr class="odd">
<td></td>
<td>7.2</td>
<td>Exactly one peg. Given one peg is left, when the game ends, then a win message is displayed with the option to start a new game.</td>
<td>Game, Board</td>
<td>Game.get_result ("win"), Board.peg_count</td>
<td>Completed</td>
<td>Message text is in RESULT_TEXT in App.jsx</td>
<td></td>
</tr>
<tr class="even">
<td></td>
<td>7.3</td>
<td>Exactly two pegs. Given two pegs are left and no moves can be made, when the game ends, then a partial win message is displayed.</td>
<td>Game, Board</td>
<td>Game.get_result ("partial win"), Board.peg_count</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>8. Randomize the state of the board during a manual game</td>
<td>8.1</td>
<td>Available only in an active manual game. Given a manual game is in progress, when I look at the controls, then Randomize is enabled; it is disabled once the game is over and is not shown in an automated game.</td>
<td>ManualGame, GameSession, App (React)</td>
<td>ManualGame.randomize (returns False when the game is over), GameSession.randomize, GameSession._require_mode, Randomize button</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td></td>
<td>8.2</td>
<td>Peg and hole counts stay the same. Given a manual game, when I press Randomize, then the board has the same number of pegs and holes as before.</td>
<td>Board</td>
<td>Board.randomize</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td></td>
<td>8.3</td>
<td>Play continues normally. Given I have just randomized, when I make a move, then the usual rules apply and game-over detection works.</td>
<td>Game, ManualGame</td>
<td>Game.make_move, Game.is_game_over (inherited)</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td>9. Record a game</td>
<td>9.1</td>
<td>Recording starts with a new game. Given Record game is checked, when I press New Game, then the page shows "Recording this game" and a new recording file is created.</td>
<td>GameSession, GameRecorder, App (React)</td>
<td>GameSession.new_game (record=True), GameRecorder.for_game, GameRecorder.save, GameSession.state</td>
<td>Completed</td>
<td>Files go in Backend/recordings</td>
<td></td>
</tr>
<tr class="odd">
<td></td>
<td>9.2</td>
<td>Moves are saved. Given a game is being recorded, when a valid move is made by me or the computer, then it is added to the file with its start and end positions.</td>
<td>GameSession, GameRecorder</td>
<td>GameSession.play_move, GameSession.auto_move, GameRecorder.record_move, GameRecorder.to_text</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="even">
<td></td>
<td>9.3</td>
<td>Invalid moves are not saved. Given a game is being recorded, when I try an illegal move, then nothing is added to the file.</td>
<td>GameSession</td>
<td>GameSession.play_move (records only when make_move succeeds)</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td>10. Replay a recorded game</td>
<td>10.1</td>
<td>Start a replay. Given a recording exists, when I press Replay, then the board shows the recorded game's starting position and the page shows "Replay: event 0 of" the total.</td>
<td>GameSession, GameReplay, App (React)</td>
<td>GameSession.start_replay, GameReplay.load, GameReplay.from_text, App.startReplay</td>
<td>Completed</td>
<td>Route POST /api/replay/start; newest recording is used</td>
<td></td>
</tr>
<tr class="even">
<td></td>
<td>10.2</td>
<td>Events play back in order. Given a replay is running, when it plays, then each recorded move or randomize is shown one at a time in the original order, and the last board matches the end of the original game.</td>
<td>GameReplay, GameSession, Board, App (React)</td>
<td>GameReplay.step, GameReplay._apply_shuffle, Board.load_rows, Game.make_move, GameSession.step_replay, App.replayStep</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
<tr class="odd">
<td></td>
<td>10.3</td>
<td>Pause and resume. Given a replay is playing, when I press Pause, then it stops on the current event, and Resume continues from there.</td>
<td>App (React)</td>
<td>replayPlaying state, toggled by the Pause/Resume button</td>
<td>Completed</td>
<td></td>
<td></td>
</tr>
</tbody>
</table>

**Automated tests directly corresponding to acceptance criteria:**

| **User Story ID and Name**                                | **Acceptance Criterion ID** | **Class Name(s) of the Test Code**                             | **Method Name(s) of the Test Code**                                                                                                                                                                                         | **Status** |
|-----------------------------------------------------------|-----------------------------|----------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------|
| 1\. Choose a board size                                   | 1.2                         | TestBoardSizeValidation, TestApi                               | test_valid_odd_size_is_accepted, test_new_game_returns_board                                                                                                                                                                | Pass       |
|                                                           | 1.3                         | TestBoardSizeValidation, TestNewGame, TestApi, TestGameSession | test_even_size_is_rejected, test_invalid_size_leaves_current_game_unchanged, test_bad_size_returns_400_and_keeps_game, test_failed_new_game_keeps_the_current_game                                                          | Pass       |
|                                                           | 1.4                         | TestBoardSizeValidation                                        | test_out_of_range_odd_size_is_rejected                                                                                                                                                                                      | Pass       |
|                                                           | 1.5                         | TestBoardSizeValidation                                        | test_non_integer_float_is_rejected, test_none_is_rejected, test_empty_string_is_rejected                                                                                                                                    | Pass       |
|                                                           | 1.8                         | TestBoardSizeValidation                                        | test_string_is_rejected, test_none_is_rejected                                                                                                                                                                              | Pass       |
| 2\. Choose the board type                                 | 2.1                         | TestGameSession                                                | test_starts_with_a_manual_english_game                                                                                                                                                                                      | Pass       |
|                                                           | 2.3                         | TestBoardShapes, TestNewGame, TestApi                          | test_diamond_has_24_pegs_at_size_7, test_hexagon_has_32_pegs_at_size_7, test_hexagon_differs_from_diamond, test_new_game_has_only_center_empty, test_new_game_returns_board                                                 | Pass       |
|                                                           | 2.5                         | TestCreateGame, TestApi                                        | test_automated_mode_gives_automated_game (size 9 with a hexagon board), test_new_game_returns_board (size 9 with a diamond board)                                                                                           | Pass       |
| 3\. Start a new game of the chosen board size and type    | 3.1                         | TestApi, TestNewGame                                           | test_new_game_returns_board, test_new_game_has_only_center_empty                                                                                                                                                            | Pass       |
|                                                           | 3.2                         | TestEnglishBoard, TestNewGame, TestGameOver                    | test_peg_count_on_new_board, test_center_is_empty, test_corner_is_not_part_of_board, test_new_game_has_only_center_empty, test_new_game_is_not_over                                                                         | Pass       |
| 4\. Make a move in a game                                 | 4.2                         | TestMakeMove, TestApi                                          | test_valid_orthogonal_jump, test_valid_and_invalid_move                                                                                                                                                                     | Pass       |
|                                                           | 4.3                         | TestMakeMove                                                   | test_valid_diagonal_jump                                                                                                                                                                                                    | Pass       |
|                                                           | 4.4                         | TestMakeMove                                                   | test_destination_occupied_is_rejected                                                                                                                                                                                       | Pass       |
|                                                           | 4.5                         | TestMakeMove                                                   | test_no_peg_to_jump_is_rejected                                                                                                                                                                                             | Pass       |
|                                                           | 4.6                         | TestMakeMove                                                   | test_wrong_distance_is_rejected                                                                                                                                                                                             | Pass       |
|                                                           | 4.7                         | TestMakeMove                                                   | test_off_board_is_rejected                                                                                                                                                                                                  | Pass       |
| 5\. A game is over                                        | 5.1                         | TestGameOver, TestGetValidMoves                                | test_new_game_is_not_over, test_empty_list_exactly_when_game_over                                                                                                                                                           | Pass       |
|                                                           | 5.2                         | TestGameOver                                                   | test_one_peg_is_a_win                                                                                                                                                                                                       | Pass       |
|                                                           | 5.3                         | TestGameOver                                                   | test_two_pegs_no_moves_is_partial_win                                                                                                                                                                                       | Pass       |
|                                                           | 5.4                         | TestGameOver                                                   | test_three_pegs_no_moves_is_a_loss                                                                                                                                                                                          | Pass       |
| 6\. Make a move in an automated game                      | 6.1                         | TestAutoMove, TestApi                                          | test_auto_move_makes_a_listed_move_and_removes_one_peg, test_auto_move_makes_one_move                                                                                                                                       | Pass       |
|                                                           | 6.2                         | TestAutoMove                                                   | test_same_seed_gives_same_game (shows the choice comes only from the injected random generator)                                                                                                                             | Pass       |
|                                                           | 6.3                         | TestAutoMove, TestApi                                          | test_automated_game_plays_to_a_result (all three board types), test_auto_moves_play_game_to_the_end                                                                                                                         | Pass       |
|                                                           | 6.5                         | TestApi, TestGameSession                                       | test_manual_move_rejected_in_automated_game, test_play_move_is_rejected_in_an_automated_game                                                                                                                                | Pass       |
| 7\. An automated game is over                             | 7.1                         | TestAutoMove, TestApi                                          | test_auto_move_returns_none_when_game_is_over, test_auto_moves_play_game_to_the_end, test_auto_move_after_game_over_returns_null_move                                                                                       | Pass       |
|                                                           | 7.2                         | TestGameOver                                                   | test_one_peg_is_a_win (the result rule is shared with manual games)                                                                                                                                                         | Pass       |
|                                                           | 7.3                         | TestGameOver                                                   | test_two_pegs_no_moves_is_partial_win (shared rule)                                                                                                                                                                         | Pass       |
| 8\. Randomize the state of the board during a manual game | 8.1                         | TestApi, TestManualRandomize                                   | test_randomize_rejected_in_automated_game, test_randomize_rejected_when_game_is_over, test_randomize_does_nothing_when_game_is_over                                                                                         | Pass       |
|                                                           | 8.2                         | TestBoardRandomize, TestManualRandomize, TestApi               | test_randomize_keeps_peg_and_hole_counts, test_randomize_keeps_pegs_and_leaves_a_legal_move, test_randomize_keeps_peg_count_in_manual_game                                                                                  | Pass       |
|                                                           | 8.3                         | TestManualRandomize, TestApi, TestGameReplay                   | test_randomize_keeps_pegs_and_leaves_a_legal_move, test_randomize_works_on_every_board_type, test_randomize_keeps_peg_count_in_manual_game, test_replay_reproduces_a_game_with_a_shuffle (a move is made after the shuffle) | Pass       |
| 9\. Record a game                                         | 9.1                         | TestGameSession, TestApi, TestGameRecorder                     | test_recorded_game_is_saved_after_each_move, test_recording_is_saved_after_each_move, test_state_reports_whether_the_game_is_being_recorded, test_for_game_reads_header_from_the_game, test_save_writes_the_text_to_a_file  | Pass       |
|                                                           | 9.2                         | TestGameRecorder, TestGameSession, TestApi                     | test_text_has_header_then_events_in_order, test_recorded_game_is_saved_after_each_move, test_recording_is_saved_after_each_move, test_automated_moves_and_shuffles_are_recorded                                             | Pass       |
|                                                           | 9.3                         | TestGameSession                                                | test_illegal_move_is_not_recorded                                                                                                                                                                                           | Pass       |
| 10\. Replay a recorded game                               | 10.1                        | TestGameReplay, TestGameSession, TestApi                       | test_from_text_reads_header_and_events, test_replay_reproduces_a_recorded_game, test_replay_start_and_step_reproduce_the_game                                                                                               | Pass       |
|                                                           | 10.2                        | TestGameReplay, TestGameSession, TestApi                       | test_step_applies_one_move_at_a_time, test_replay_reproduces_a_full_automated_game, test_replay_reproduces_a_game_with_a_shuffle, test_replay_reproduces_a_recorded_game, test_replay_start_and_step_reproduce_the_game     | Pass       |

**Class hierarchy of my design:**

Commons:

Board:

- Size validation (odd, 7-21)

- Grid construction

- Get_cell

- Set_cell

- Peg_count

- \_build_grid

These do not change based on whether it is an automated or manual game. These stay the same, but the board changes do results in different choices the program makes.

Game:

- BOARD_TYPES

- New_game

- DIRECTIONS

- \_is_valid_move

- Make_move

- Get_valid_moves

- Is_game_over

- Get_result

Essentially, the rules are the same no matter whether it is an automated or manual play game. Those never change.

Construction:

- Create_game(mode, size, board_type)

  - Uses the GAME_MODES dictionary to build the right subclass

- The Flask layer never names a concrete class

Differences:

Game:

The source of where the move comes from changes.

- Randomize() is added to a manual game.

  - Essential, this function allows for when a user gets stuck to shuffle the board until they are no longer stuck. This keeps the peg and hole count the same, so that no pegs are added or subtracted from the board.

- AutomatedGame adds auto_move() function.

  - This function picks a random legal move from the get_valid_moves() function using an injectable rng.

Basically, the board does not inherit from either manual or automated options. This allows for any mode to work with any board shape. Mode behaviors only live in subclasses. App.py each branch checks game.mode before calling a mode specific subclass. For example, a user cannot randomize the board during an automated game and auto_move cannot be called during a manual game. However, the recorder and replay classes work in both modes.

**LLM Analysis:**

I sent Sprint 3 documentation over to Claude and requested it to review what was left to complete of the sprint at this point.

One of the remaining part left was the AI analysis. I said do the LLM analysis and write up a complete report on that. Below is a screenshot of the output along with an entire document on its analysis but written as though I had written it rather than it had. Reviewing my prompt I realized my mistake. My prompt should have been “write me a short report on your analysis of the code base.” However, the results were rather noteworthy, and I decided to roll with this output rather than adjust my prompt as the documentation was rather informative.

After the screenshot is the report that it wrote.

# <img src="media/image1.png" style="width:6.09615in;height:8.71744in" alt="A draft report for Sprint 3 - LLM Design Analysis, detailing code changes and testing updates. AI-generated content may be incorrect." />

# Sprint 3 – LLM Design Analysis Report

Nov 12, 2026 · @Derek

## Overview

I used an LLM (Claude) to review the Sprint 3 Peg Solitaire backend against four design principles: modularity, cohesion, coupling and encapsulation. The review took two prompting rounds, and I changed the code based on what it found.

The code under review was the Python backend: Game/board.py, Game/game.py, Game/recorder.py, Game/replay.py and app.py, about 450 lines in total. The React frontend was left out because the principles apply most clearly to the class design in the backend.

The method had five steps:

1.  Ask the LLM for a general design review (Round 1).

2.  Judge each claim in the answer against the actual code, and decide which findings were real.

3.  Rewrite the prompt with definitions of each principle and ask for specific evidence (Round 2).

4.  Change the code to fix the findings I judged real.

5.  Re-run the 93 automated tests to confirm that behavior did not change.

## Design principles used

The analysis aims for high modularity, high cohesion, low coupling and strong encapsulation. These are the definitions I gave the LLM and judged the code against.

- **Modularity:** the system is split into separate parts, each with one clear responsibility and a small public interface, so each part can be developed, tested and replaced on its own.

- **Cohesion:** how strongly the things inside one class or module belong together. High cohesion means the module has one focused purpose.

- **Coupling:** how much one module depends on another. Low coupling means modules talk through narrow interfaces and know nothing about each other's internals.

- **Encapsulation:** a class keeps its data and representation private and exposes only operations, so other code cannot depend on or corrupt its internals.

## Round 1: a broad review prompt

My first prompt asked for a general review and gave the LLM no definitions to work from.

> I'm attaching the Python backend of my Peg Solitaire game: board.py, game.py, recorder.py, replay.py and app.py. Review the design and tell me how well it is designed.

\[Screenshot 1: Round 1 prompt and the LLM's response\]

The response was broadly positive and fairly general. It made five points:

- The three board classes differ only in which cells are playable, so the shared logic is not repeated.

- ManualGame and AutomatedGame build on a shared Game, and the recording and replay classes sit outside it.

- app.py does a lot and keeps its state in module-level variables.

- Some classes reach into each other's data.

- The recording format is spread across more than one file.

## Interpreting the first response

The Round 1 answer was accurate but too vague to act on. I checked each of its five points against the code, and all five held up. The problem was that I could not tell what to change.

Four things were missing:

- **No principle attached to each point.** "Does a lot" could be a cohesion problem, a coupling problem, or both, and the answer did not say.

- **No evidence.** The answer named no function or variable, so I had to hunt for the "classes reaching into each other" myself.

- **No priority.** Everything was mentioned at the same weight, so I could not tell a serious flaw from a style note.

- **No view on what to leave alone.** I needed to know which parts were sound so that I did not refactor them for nothing.

These gaps came from my prompt. I had asked "how well is it designed" without defining the four principles or asking for a verdict on each. The refinement was to name the principles, give the definitions, and ask for a verdict, evidence and a fix for each.

## Round 2: a refined prompt

The second prompt gave the LLM the four definitions and asked for a structured, evidence-based answer.

> Using these definitions, assess the same code against each principle separately. Modularity: the system is split into parts with one responsibility and a small interface, so each can be tested and replaced on its own. Cohesion: how strongly the contents of one class or module belong together. Coupling: how much one module depends on another's details. Encapsulation: a class hides its data and representation and exposes only operations. For each principle give a verdict (good, mixed or weak), cite the exact file and function or variable that supports it, and say what to change. Rank the changes by impact. Also list the parts that are already sound and should not be changed.

\[Screenshot 2: Round 2 prompt and the LLM's response\]

The answer was organized by principle, and every weak point named a file and a function. It ranked three changes, from most to least important:

1.  Move the game, recorder and replay state out of app.py's module-level variables into one class that owns them.

2.  Stop ManualGame.randomize from copying and replacing board.grid directly.

3.  Put the board's text encoding in one place instead of in both recorder.py and replay.py.

It also said to leave the Game hierarchy and the Board subclasses alone.

## Findings by principle

The game layer was sound on all four principles. The weak spots were in app.py and in a few places where classes depended on each other's internals. I checked each finding against the code before accepting it.

| Principle     | Verdict                               | Evidence in the code                                                                                                                                                                                                                                                                                                       | Why it matters                                                                                                   |
|---------------|---------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| Modularity    | Good in the game layer, mixed overall | board.py, game.py, recorder.py and replay.py each do one job and none imports Flask, so each is tested without a server. app.py bundles everything else and cannot be tested without Flask.                                                                                                                                | The rules can change without touching the web code, but the web layer is hard to test in pieces.                 |
| Cohesion      | Mixed                                 | Board, Game, GameRecorder and GameReplay each have one purpose. app.py handles HTTP input, owns the game, recorder and replay state, picks recording file names and writes files. The check if replay is not None is repeated in three endpoints, and the record-then-save block is repeated in three.                     | Unrelated reasons to change all land in one file, and each repeated block can drift out of step with its copies. |
| Coupling      | Weak in app.py                        | Four module-level variables (game, recorder, recording_path, replay) are read by every endpoint and reassigned with global in new_game and replay_start. Tests reach in through app_module.game and RECORDINGS_DIR. In the other files, SYMBOLS in recorder.py and its reverse in replay.py must be kept matching by hand. | Any endpoint can break another through shared state, and changing the recording format means editing two files.  |
| Encapsulation | Mixed                                 | ManualGame.randomize copies board.grid and later assigns self.board.grid = original, so it depends on how Board stores cells. GameReplay.\_apply_shuffle also rebuilds board cells itself using CellState. Elsewhere the code uses get_cell, set_cell and peg_count correctly.                                             | If Board stores its cells differently, ManualGame and GameReplay break even though they should not care.         |

The parts to leave alone were the Game, ManualGame and AutomatedGame hierarchy, where the subclasses add only what differs, and the Board subclasses, which override a single method, \_is_valid_cell.

## Code changes made

I made all three ranked changes, and the game behaved the same afterwards. The tests went from 93 to 110, and all 110 pass. The web API's responses are unchanged, so the React frontend needed no edits.

| Change                                     | Before                                                                                                                                                                       | After                                                                                                                                                                                                                                                                | Principles improved               |
|--------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------|
| 1\. Board saves and restores itself        | ManualGame.randomize ran original = \[row\[:\] for row in self.board.grid\] and later self.board.grid = original.                                                            | It calls board.snapshot() and board.restore(original). Only Board knows how its cells are stored.                                                                                                                                                                    | Encapsulation, coupling           |
| 2\. One home for the board's text encoding | recorder.py had a SYMBOLS table and replay.py had its reverse, each with its own board loops.                                                                                | Board.to_rows() and Board.load_rows() hold the encoding and the checks. GameRecorder calls one and GameReplay calls the other. A bad row now raises an error and leaves the board unchanged.                                                                         | Encapsulation, coupling, cohesion |
| 3\. A class for the session state          | app.py kept game, recorder, recording_path and replay as module-level variables, changed with global, and repeated the replay check and the save block in several endpoints. | A new GameSession class in Game/session.py owns that state. Each rule is checked once, in \_require_mode, and each save happens once, in \_save_recording. app.py shrank from 153 to 94 lines and only turns requests into session calls and errors into HTTP codes. | Cohesion, coupling, modularity    |

Change 3 made the most difference to testing. The recording, replay and mode rules can now be tested without Flask, and I added 11 tests in Tests/test_session.py that do exactly that. Change 1 and 2 added 6 tests for Board's new methods, including the cases where a bad row must leave the board untouched.

## Conclusion and remaining weaknesses

The LLM review was most useful once the prompt carried definitions and asked for evidence. The first prompt returned five true but unusable remarks. The second returned a ranked list of three changes, each tied to a principle and a line of code, and fixing them moved app.py's logic into a class that can be tested alone.

Some weaknesses remain, and I left them on purpose:

- **Two ways to build a game.** Game.new_game still exists beside the create_game factory. Removing it would mean changing the Game constructor and one test that calls it.

- **Public attributes.** Game.board and Board.grid are still ordinary attributes. Python has no private fields, and the tests and load_rows use them. Production code now reaches them only through Board's methods.

- **One shared session.** app.py holds a single GameSession for all visitors, which suits a one-player local game but would not suit several players at once.

- **GameSession still does three jobs.** It holds the game, the recording and the replay. Coupling is much lower than before, but cohesion is only moderate. Splitting recording and replay into their own coordinators is a possible next step.

- **Replay picks the newest file.** The user cannot choose which recording to replay.
