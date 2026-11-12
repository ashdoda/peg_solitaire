import random

import pytest

from Game.game import AutomatedGame, ManualGame
from Game.recorder import GameRecorder
from Game.replay import GameReplay


class TestGameReplay:
    def test_from_text_reads_header_and_events(self):
        replay = GameReplay.from_text("BOARD diamond 9\nMODE manual\nMOVE 4 2 4 4\n")
        assert replay.game.board_type == "diamond"
        assert replay.game.board.size == 9
        assert len(replay.events) == 1

    def test_step_applies_one_move_at_a_time(self):
        replay = GameReplay.from_text("BOARD english 7\nMODE manual\nMOVE 3 1 3 3\n")
        assert replay.has_next()
        replay.step()
        assert replay.game.board.peg_count() == 31
        assert not replay.has_next()
        assert replay.step() is None

    def test_illegal_move_in_recording_is_rejected(self):
        replay = GameReplay.from_text("BOARD english 7\nMODE manual\nMOVE 0 0 0 2\n")
        with pytest.raises(ValueError):
            replay.step()

    @pytest.mark.parametrize("text", [
        "",
        "MODE manual\nBOARD english 7\n",
        "BOARD english seven\nMODE manual\n",
        "BOARD english 7\nMODE manual\nJUMP 1 2 3 4\n",
    ])
    def test_malformed_recordings_are_rejected(self, text):
        with pytest.raises(ValueError):
            GameReplay.from_text(text)

    def test_replay_reproduces_a_full_automated_game(self):
        game = AutomatedGame(7, "hexagon", rng=random.Random(3))
        recorder = GameRecorder.for_game(game)
        while (move := game.auto_move()) is not None:
            recorder.record_move(*move)
        replay = GameReplay.from_text(recorder.to_text())
        while replay.has_next():
            replay.step()
        assert replay.game.board.grid == game.board.grid

    def test_replay_reproduces_a_game_with_a_shuffle(self):
        game = ManualGame(7, "english")
        recorder = GameRecorder.for_game(game)
        game.make_move(3, 1, 3, 3)
        recorder.record_move(3, 1, 3, 3)
        game.randomize(random.Random(4))
        recorder.record_shuffle(game.board)
        move = game.get_valid_moves()[0]
        game.make_move(*move)
        recorder.record_move(*move)
        replay = GameReplay.from_text(recorder.to_text())
        while replay.has_next():
            replay.step()
        assert replay.game.board.grid == game.board.grid