# Sprint 5

1.  **Code Review:**

**Classes Reviewed:** Game (along with subclasses ManualGame and AutomatedGame), GameSession, and Solver

**Date:** 12/11/2026

**Time Duration:** 1 hour

| Checklist | Checklist Item |  | Findings |
|---|---|---|---|
| Coding Standards | Are the naming conventions violated? | No | Classes are PascalCase (GameSession), methods are snake\_case (get\_valid\_moves), constants are UPPER\_CASE (BOARD\_TYPES). The React code uses camelCase (newGame). |
| Coding Standards | Is the ordering convention of method arguments violated? | Yes | Moves are always (from\_row, from\_col, to\_row, to\_col). But create\_game(mode, size, board\_type) and Game(size, board\_type) differ from GameRecorder(board\_type, size, mode) and GameReplay(board\_type, size, mode, events). |
| Coding Standards | Any comments meaningless or inconsistent with the code? | No | Comments match the code. The DIRECTIONS comment lists up, down, left, right and diagonals, and the 8 offsets match that. |
| Coding Standards | Any code block has an inconsistent formatting style? | Yes | game.py has a space before the bracket in HexagonBoard ), trailing spaces after EnglishBoard,  and no blank line between is\_game\_over and get\_result. game.py and recorder.py end without a newline. |
| Coding Standards | Any indentations inconsistent? | Yes | Python uses 4 spaces everywhere. App.jsx is inconsistent: the children of the left-column and board-wrapper divs are not indented under them. |
| Coding Standards | Are docstrings missing on public classes or methods? | Yes | Game, Board, make\_move and get\_valid\_moves have none. ManualGame, AutomatedGame, GameSession and Solver have them. |
| Design Principles | Any class/method not wellmodularized? | Yes | GameSession.new\_game does four jobs: builds the game, clears the replay and recording, makes the file path, saves the file. Solver.plan is about 45 lines with a nested search function. |
| Design Principles | Any class with poor abstraction? | Yes | Game has no mode, only ManualGame and AutomatedGame do, so a bare Game can't be recorded or shown (bug 2). There are also two ways to build a game: Game.new\_game and create\_game. |
| Design Principles | Is the visibility of any variable, method, and class inappropriate? | Yes | GameSession.game, .recorder, .recording\_path and .replay are public, but only the session should change them. Game.board and Board.grid are public too. \_is\_valid\_move, \_plan and the Solver helpers are correctly private. |
| Design Principles | Is design by contract (pre/postcondition) violated? | Yes | No pre or postconditions are written down. Board.\_\_init\_\_ checks size and make\_move checks legality, but Board.set\_cell has no bounds check (bug 1). Solver.plan should return only legal moves, and test\_smart.py checks that. |
| Design Principles | Is the Open-Closed Principle violated? | Yes | A new board type needs one Board subclass and one line in BOARD\_TYPES, which is fine. But the React radio list [english, hexagon, diamond] is hard-coded, and GameSession checks the strings manual and automated. |
| Design Principles | Is the Single Responsibility Principle violated? | Yes | GameSession holds the game, the recording and the replay. The App component in App.jsx does state, API calls, timers and drawing in about 350 lines. Game itself only holds rules. |
| Code Smells | Are there magic numbers? | Yes | Game.get\_result uses pegs == 1 and pegs == 2. DIRECTIONS is raw offsets. App.jsx has 400, 2000, 520, 36, 260 and 90. Board.MIN\_SIZE and RESET\_AFTER\_MS are named correctly. |
| Code Smells | Are there unnecessary global / class variable? | Yes | The only global is session in app.py. Flask routes need it, but it is one game shared by every visitor with no lock (bug 3). |
| Code Smells | Is there duplicate code? | Yes | GameSession.play\_move, auto\_move and randomize each repeat the same record-then-save block. (from\_row + to\_row) // 2 is in both \_is\_valid\_move and make\_move. Every route in app.py repeats the same try/except ValueError. Solver.\_moves repeats the jump rule from Game. |
| Code Smells | Are there long methods? | Yes | Solver.plan (about 45 lines) and the App component (about 350 lines). Every Game method is under 15 lines. |
| Code Smells | Is there any long parameter list? | Yes | A move is four loose ints passed through make\_move, \_is\_valid\_move, record\_move and play\_move. GameSession.new\_game takes 5 arguments. newGame in App.jsx takes 6, two of them true/false flags. |
| Code Smells | Is there over-complex expression? | Yes | Board.load\_rows: (state == CellState.INVALID) != off\_board. HexagonBoard: col\_offset <= center - (row\_offset + 1) // 2. cellPx in App.jsx is a Math.max of a Math.min of 4 values. |
| Code Smells | Is there switch or if-then-else  that needs to be replaced with polymorphism | Yes | AutomatedGame.auto\_move uses if self.smart to pick random or planned moves. This could be two small move-picker classes. GameSession.\_require\_mode and bannerText in App.jsx also branch on mode strings. create\_game uses a dict instead of if/elif, which is the right approach. |
| Code Smells | Any variable or method name whose intent is unclear? | Yes | In Solver, f, o and t mean from, over and to, and r\_c is an index name in \_\_init\_\_. moved in App.jsx doesn't say that a move has been played. d\_row, d\_col and mid\_row are clear. |
| Code Smells | Any similar methods in different classes? | Yes | Game.get\_valid\_moves and Solver.\_moves both list legal jumps. GameSession.play\_move and GameReplay.step both apply moves. GameRecorder.to\_text and GameReplay.from\_text must match each other's format but are in two files. ManualGame.randomize and Board.randomize share a name, but one calls the other, which is fine. |
| Code Smells | Is error handling inconsistent? | Yes | make\_move returns False, auto\_move returns None, Board and GameSession raise ValueError, and a missing recording raises FileNotFoundError. app.py has to handle each style. |

**Bugs**

| Buggy code snippet | What is the bug? | Why is it a bug? |
|---|---|---|
| self.grid[row][col] = state  (Board.set\_cell) | No bounds check. On a 7x7 English board, set\_cell(-1, -1, PEG) changed cell (6, 6) and the peg count went from 32 to 33. | Python negative indexes wrap around, so a bad index edits the wrong cell instead of failing. get\_cell guards this but set\_cell doesn't. Only make\_move calls it today, after checking. |
| class Game: (mode is only set on ManualGame and AutomatedGame) | GameRecorder.for\_game(Game(7, "english")) raises AttributeError: 'Game' object has no attribute 'mode'. | Game is a public base class, but a bare Game can't be recorded or shown by GameSession.state(). Production code never builds one, so it stays hidden. Fix: give Game a mode or make it abstract. |
| session = GameSession(RECORDINGS\_DIR)  (app.py) | One shared session with no lock. Flask handles requests in threads, so two /api/auto-move requests at once can both read the plan and both move. | The same plan step can run twice or the recording can be written out of order. I added a guard in the React app, but the server isn't protected. Fix: a threading.Lock in GameSession. |
| app.run(debug=True)  (app.py) | Debug mode is left on in the committed code. | It turns on Werkzeug's interactive debugger, which can run code if the server is ever reachable beyond localhost. It also restarts the server whenever a file changes. |

2.  **How adequately has the code been tested.**

1.  Somewhat. All 10 user has at least one automated acceptance test, but only 35 out the 45 AC are covered. The AC’s that don’t have automated test I went through and tested them manual. For example, 1.1 board size field shows 7 on launch was tested each time the game is launched or the page is refreshed. With 1.7 basically I just resized the window several times to make sure that the board resized at max values and a few other sizes. 6.4 I tested it by hitting pause during an autoplay to make sure it worked.

2.  Positives that have been considered:

- Sizes 7, 9, 15 and 21 are accepted (test_valid_odd_size_is_accepted).

- A valid orthogonal and a valid diagonal jump both move the peg (test_valid_orthogonal_jump, test_valid_diagonal_jump).

- An automated game plays to a finish on all three board types (test_automated_game_plays_to_a_result).

- Randomize keeps the peg and hole counts the same (test_randomize_keeps_peg_and_hole_counts).

- A recorded game replays to the same final board.

> Negative that have been considered:

- Sizes 7, 9, 15 and 21 are accepted (test_valid_odd_size_is_accepted).

- A valid orthogonal and a valid diagonal jump both move the peg (test_valid_orthogonal_jump, test_valid_diagonal_jump).

- An automated game plays to a finish on all three board types (test_automated_game_plays_to_a_result).

- Randomize keeps the peg and hole counts the same (test_randomize_keeps_peg_and_hole_counts).

- A recorded game replays to the same final board.

> Malicious that have been considered:

- Sizes 7, 9, 15 and 21 are accepted (test_valid_odd_size_is_accepted).

- A valid orthogonal and a valid diagonal jump both move the peg (test_valid_orthogonal_jump, test_valid_diagonal_jump).

- An automated game plays to a finish on all three board types (test_automated_game_plays_to_a_result).

- Randomize keeps the peg and hole counts the same (test_randomize_keeps_peg_and_hole_counts).

- A recorded game replays to the same final board.

> What’s Missing:

- Criterion 1.8 lists a script tag, 1e3 and a very long string, but there are no tests for those exact inputs.

- No test sends broken JSON to the API or tries size True.

- Only the size field gets this kind of testing. The move coordinates, board type, mode and Record flag don't.

> Improvement:

- Add those exact inputs as parameterized tests.

- Add a short fuzz test that sends random strings, numbers and nested values to every route and checks that the server never returns a 500.

3.  Unit testing beyond the acceptance tests for the implemented features:

- Yes. 119 backend tests run in total, and many check single methods, not user-story behavior.

- Board: TestBoardShapes checks the peg count of each board shape, and TestBoardSnapshotAndEncoding checks snapshot, restore and the row text.

- Game: TestGetValidMoves checks the list of legal moves, and TestCreateGame checks the game factory.

- GameRecorder, GameReplay and GameSession each have their own test file for file format, parsing and state handling.

- Solver has tests that smart games only make legal moves and beat random play.

- The React screen has no unit tests.

4.  Code coverage obtained for testing the main features (as per claude):

- Measured with coverage.py, counting both statements and branches, on the Python backend: 96% overall.

- By file: board.py 99%, game.py 96%, recorder.py 100%, replay.py 96%, session.py 99%, solver.py 97%, app.py 90%.

- Not measured: the React code, which has no tests.

- The lines not covered:

  - Board.\_is_valid_cell raising "not implemented" (the abstract method)

  - ManualGame.randomize giving up after 1000 tries and restoring the board

  - the smart game falling back to a random move when no plan exists

  - the Solver time and node limit cutting the search short

  - a replay file with a wrong header word

  - in app.py, the bad-coordinates error on the move route, a damaged recording on replay start, and non-numeric size passthrough

5.  Tests added to improve coverage:

- Yes, but as part of changes, not from a coverage report. The tests grew from 93 to 110 when I added GameSession and its 11 tests, then to 119 with the Smart Clanker tests.

- The coverage run above is what showed the gaps. The next tests to add are the ones for the uncovered lines in the list under d, starting with app.py, which is the lowest at 90%.

- If you ran coverage earlier in the semester, change this answer to match.

6.  Other automated tests (was fuzzing checked):

- No fuzzing.

- Closest things I have: full automated games played to the end on every board type with a seeded random generator, and a test that the same seed gives the same game.

- Outside the test suite, I played 360 random games and checked each final board for a leftover legal jump. None had one.

- Reason I haven't fuzzed: the input surface is small (a size field and four move numbers), so I focused on listed cases first.

7.  Improvements for testing, especially the testing of game logic:

- Add property-based tests with Hypothesis that check rules that must always hold:

- every move removes exactly one peg

  - the game is over only when no legal jump exists

  - Randomize keeps the peg and hole counts

  - recording and replaying any random game ends on the same board

- Add an independent legal-move checker in the tests, like the one I used for the 360-game check, and compare it with get_valid_moves. The same idea works for checking Solver.

- Test boundary sizes (7 and 21) on all three board types, with known peg counts.

- Add the missing malicious-input tests and a fuzz test on every API route that checks the server never returns a 500.

3.  **Summarize the lessons learned from the entire project:**

I gained the experience of the agile development process. As the sprints went on, I learned how to change my development timeline and how to add on new and unexpected needs that the client (the professor had). This allowed me the opportunity to learn how to pivot with my planning and allowed for me to thoroughly implement testing throughout rather than just at the end of the testing. Overall, I think it resulted in a much more robust application. I also haven’t done a ton of work with frontend development until this class. In fact I think this is the first class that I have touched frontend development. Although I have done some minor frontend work in personal none of it has really been noteworthy. I also learned how to better direct agents through the development process rather than working function to function with it.

I believe the overall design of the project has been implemented well. Design wise the rules sit in Game.py and the three board shapes only override one method. The \_is_valid_cell. Manual and automated play are separate subclasses, so any mode works on any board, and create_game builds the right one without the wed layer naming a class. The LLM design review led to real changes. GameSession now owns the game, recording/replay state, and Board saves and restores itself. The tests went from 93 to 110 with no behavior changes. Testing coverage speaking the 119 tests pass with 96% statement and branch coverage (96% comes from claude). Each test is named after the acceptance criteria that they cover. The coding style is consistent and does follow PEP 8. The work was tracked as user stories with prioritiesm estimates and acceptance criteria, and each sprint document recorded what was done and what was left outside of Sprint 5.

With all this in mind there is room for improvement. Board.set_cell has no bounds check. A bare Game has no mode. The shared session has no lock. Debug=True is left on in app.py. GameSession still does three jobs probably not great. The App component is about 350 lines and not segmented well at all. Board types and mode names are hard-coded in the React code. New_game and create_game both build a game and there could be issues there in the long run. Replay can’t choose which recording to play and just plays the last one. Although documentation was maintained throughout the development process at times it lagged stating to-do when an item was completed. The frontend design work is actually rather basic and lacks any real pizazz. Its just kind of there. There’s no real imagination behind. I think this is partially due to my lack of enthusiasm for the game. It didn’t ignite the creative within. I will say when the game still stated autoplay there where moments that kind of annoyed. This is why I implemented a “Smart Clanker” mode. Watching the random moves bothered me and made me wonder if there was a way to improve it. That’s why I added a heuristics and look ahead methods while implementing the mode. It brought me more significant joy knowing that it was a possibility.

I could improve my development process by reducing my procrastination significantly. This project really highlighted my ability to procrastinate significantly. It has always been a struggle of mine, but I am continuously looking for ways to improve this fault of mine. Progress is being made each and every day, but I can still see significant room for improvement.
