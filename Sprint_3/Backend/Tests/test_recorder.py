from Game.game import ManualGame
from Game.recorder import GameRecorder


class TestGameRecorder:
    def test_text_has_header_then_events_in_order(self):
        recorder = GameRecorder("english", 7, "manual")
        recorder.record_move(3, 1, 3, 3)
        recorder.record_move(1, 2, 3, 2)
        assert recorder.to_text().splitlines() == [
            "BOARD english 7", "MODE manual",
            "MOVE 3 1 3 3", "MOVE 1 2 3 2",
        ]

    def test_for_game_reads_header_from_the_game(self):
        game = ManualGame(9, "hexagon")
        recorder = GameRecorder.for_game(game)
        assert recorder.to_text().splitlines()[:2] == ["BOARD hexagon 9", "MODE manual"]

    def test_shuffle_line_encodes_the_whole_board(self):
        game = ManualGame(7, "english")
        recorder = GameRecorder.for_game(game)
        recorder.record_shuffle(game.board)
        line = recorder.to_text().splitlines()[2]
        assert line.startswith("SHUFFLE ")
        rows = line.split(" ", 1)[1].split("/")
        assert len(rows) == 7
        assert rows[0] == "xxoooxx"   # corners are off the board
        assert rows[3] == "ooo.ooo"   # center is the hole

    def test_save_writes_the_text_to_a_file(self, tmp_path):
        recorder = GameRecorder("diamond", 7, "automated")
        recorder.record_move(3, 1, 3, 3)
        path = tmp_path / "game.txt"
        recorder.save(path)
        assert path.read_text(encoding="utf-8") == recorder.to_text()