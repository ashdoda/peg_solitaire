import pytest

from Game.session import GameSession


@pytest.fixture
def session(tmp_path):
    return GameSession(tmp_path)


class TestGameSession:
    def test_starts_with_a_manual_english_game(self, session):
        state = session.state()
        assert state["mode"] == "manual"
        assert state["boardType"] == "english"
        assert state["recording"] is False
        assert state["replay"] is None

    def test_failed_new_game_keeps_the_current_game(self, session):
        with pytest.raises(ValueError):
            session.new_game("manual", 8, "english")
        assert session.state()["size"] == 7

    def test_play_move_is_rejected_in_an_automated_game(self, session):
        session.new_game("automated", 7, "english")
        with pytest.raises(ValueError):
            session.play_move(3, 1, 3, 3)

    def test_auto_move_is_rejected_in_a_manual_game(self, session):
        with pytest.raises(ValueError):
            session.auto_move()

    def test_recorded_game_is_saved_after_each_move(self, session, tmp_path):
        session.new_game("manual", 7, "english", record=True)
        session.play_move(3, 1, 3, 3)
        files = list(tmp_path.glob("game_*.txt"))
        assert len(files) == 1
        assert files[0].read_text().splitlines() == [
            "BOARD english 7", "MODE manual", "MOVE 3 1 3 3"]

    def test_unrecorded_game_writes_no_file(self, session, tmp_path):
        session.play_move(3, 1, 3, 3)
        assert list(tmp_path.glob("game_*.txt")) == []

    def test_replay_without_recordings_raises_file_not_found(self, session):
        with pytest.raises(FileNotFoundError):
            session.start_replay()

    def test_step_replay_without_a_replay_raises(self, session):
        with pytest.raises(ValueError):
            session.step_replay()

    def test_replay_reproduces_a_recorded_game(self, session):
        session.new_game("manual", 7, "english", record=True)
        session.play_move(3, 1, 3, 3)
        session.randomize()
        recorded_pegs = session.state()["pegCount"]
        session.start_replay()
        assert session.state()["pegCount"] == 32
        while session.step_replay() is not None:
            pass
        assert session.state()["pegCount"] == recorded_pegs
        assert session.state()["replay"]["finished"] is True

    def test_moves_and_randomize_are_blocked_during_a_replay(self, session):
        session.new_game("manual", 7, "english", record=True)
        session.start_replay()
        with pytest.raises(ValueError):
            session.play_move(3, 1, 3, 3)
        with pytest.raises(ValueError):
            session.randomize()

    def test_new_game_ends_a_replay(self, session):
        session.new_game("manual", 7, "english", record=True)
        session.start_replay()
        session.new_game("manual", 7, "english")
        assert session.state()["replay"] is None

    def test_illegal_move_is_not_recorded(self, session, tmp_path):
        session.new_game("manual", 7, "english", record=True)
        assert session.play_move(0, 0, 0, 2) is False  # (0, 0) is off the English board
        recording = next(tmp_path.glob("game_*.txt"))
        assert recording.read_text().splitlines() == ["BOARD english 7", "MODE manual"]
