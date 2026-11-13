from app import app
import app as app_module
from Game.board import CellState


def setup_method(self=None):
    pass


class TestApi:
    def setup_method(self):
        self.client = app.test_client()
        self.client.post("/api/new-game",
                         json={"size": "7", "boardType": "english"})

    def test_new_game_returns_board(self):
        response = self.client.post(
            "/api/new-game", json={"size": "9", "boardType": "diamond"})
        assert response.status_code == 200
        assert response.get_json()["size"] == 9

    def test_bad_size_returns_400_and_keeps_game(self):
        response = self.client.post(
            "/api/new-game", json={"size": "8", "boardType": "english"})
        assert response.status_code == 400
        assert self.client.get("/api/state").get_json()["size"] == 7

    def test_valid_and_invalid_move(self):
        ok = self.client.post("/api/move", json={
            "fromRow": 3, "fromCol": 1, "toRow": 3, "toCol": 3})
        assert ok.get_json()["valid"] is True
        bad = self.client.post("/api/move", json={
            "fromRow": 3, "fromCol": 1, "toRow": 3, "toCol": 3})
        assert bad.get_json()["valid"] is False

    def test_new_game_defaults_to_manual(self):
        assert self.client.get("/api/state").get_json()["mode"] == "manual"

    def test_new_automated_game_reports_mode(self):
        response = self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "mode": "automated"})
        assert response.status_code == 200
        assert response.get_json()["mode"] == "automated"

    def test_bad_mode_returns_400_and_keeps_game(self):
        response = self.client.post("/api/new-game", json={
            "size": "9", "boardType": "english", "mode": "robot"})
        assert response.status_code == 400
        state = self.client.get("/api/state").get_json()
        assert state["size"] == 7 and state["mode"] == "manual"

    def start_automated(self):
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "mode": "automated"})

    def test_auto_move_rejected_in_manual_game(self):
        response = self.client.post("/api/auto-move")
        assert response.status_code == 400

    def test_auto_move_makes_one_move(self):
        self.start_automated()
        response = self.client.post("/api/auto-move")
        data = response.get_json()
        assert response.status_code == 200
        assert data["move"] is not None
        assert data["pegCount"] == 31  # the English board starts with 32 pegs

    def test_auto_moves_play_game_to_the_end(self):
        self.start_automated()
        data = {}
        for _ in range(100):  # a 7x7 English game can't last this many moves
            data = self.client.post("/api/auto-move").get_json()
            if data["gameOver"]:
                break
        assert data["gameOver"] is True
        assert data["result"] in ("win", "partial win", "loss")

    def test_auto_move_after_game_over_returns_null_move(self):
        self.start_automated()
        for _ in range(100):
            if self.client.post("/api/auto-move").get_json()["gameOver"]:
                break
        response = self.client.post("/api/auto-move")
        assert response.status_code == 200
        assert response.get_json()["move"] is None

    def test_manual_move_rejected_in_automated_game(self):
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "mode": "automated"})
        response = self.client.post("/api/move", json={
            "fromRow": 3, "fromCol": 1, "toRow": 3, "toCol": 3})
        assert response.status_code == 400
        assert self.client.get("/api/state").get_json()["pegCount"] == 32

    def test_randomize_keeps_peg_count_in_manual_game(self):
        self.client.post("/api/move", json={
            "fromRow": 3, "fromCol": 1, "toRow": 3, "toCol": 3})
        before = self.client.get("/api/state").get_json()["pegCount"]
        response = self.client.post("/api/randomize")
        data = response.get_json()
        assert response.status_code == 200
        assert data["pegCount"] == before
        assert data["gameOver"] is False

    def test_randomize_rejected_in_automated_game(self):
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "mode": "automated"})
        assert self.client.post("/api/randomize").status_code == 400

    def test_randomize_rejected_when_game_is_over(self):
        game = app_module.session.game
        for r in range(7):
            for c in range(7):
                if game.board.get_cell(r, c) == CellState.PEG:
                    game.board.set_cell(r, c, CellState.EMPTY)
        game.board.set_cell(3, 3, CellState.PEG)
        assert self.client.post("/api/randomize").status_code == 400

    def test_recording_is_saved_after_each_move(self, tmp_path, monkeypatch):
        monkeypatch.setattr(app_module.session, "recordings_dir", tmp_path)
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "record": True})
        self.client.post("/api/move", json={
            "fromRow": 3, "fromCol": 1, "toRow": 3, "toCol": 3})
        files = list(tmp_path.glob("game_*.txt"))
        assert len(files) == 1
        assert files[0].read_text().splitlines() == [
            "BOARD english 7", "MODE manual", "MOVE 3 1 3 3"]

    def test_no_file_is_written_when_record_is_off(self, tmp_path, monkeypatch):
        monkeypatch.setattr(app_module.session, "recordings_dir", tmp_path)
        self.client.post("/api/new-game", json={"size": "7", "boardType": "english"})
        self.client.post("/api/move", json={
            "fromRow": 3, "fromCol": 1, "toRow": 3, "toCol": 3})
        assert list(tmp_path.glob("game_*.txt")) == []

    def test_automated_moves_and_shuffles_are_recorded(self, tmp_path, monkeypatch):
        monkeypatch.setattr(app_module.session, "recordings_dir", tmp_path)
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "mode": "automated", "record": True})
        self.client.post("/api/auto-move")
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "record": True})
        self.client.post("/api/randomize")
        texts = [f.read_text() for f in sorted(tmp_path.glob("game_*.txt"))]
        assert "MODE automated" in texts[0] and "MOVE " in texts[0]
        assert "SHUFFLE " in texts[1]

    def test_replay_start_and_step_reproduce_the_game(self, tmp_path, monkeypatch):
        monkeypatch.setattr(app_module.session, "recordings_dir", tmp_path)
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "record": True})
        self.client.post("/api/move", json={
            "fromRow": 3, "fromCol": 1, "toRow": 3, "toCol": 3})
        started = self.client.post("/api/replay/start").get_json()
        assert started["pegCount"] == 32
        assert started["replay"] == {"position": 0, "total": 1, "finished": False}
        stepped = self.client.post("/api/replay/step").get_json()
        assert stepped["pegCount"] == 31
        assert stepped["replay"]["finished"] is True

    def test_replay_start_without_recordings_returns_404(self, tmp_path, monkeypatch):
        monkeypatch.setattr(app_module.session, "recordings_dir", tmp_path / "missing")
        assert self.client.post("/api/replay/start").status_code == 404

    def test_replay_step_without_replay_returns_400(self):
        assert self.client.post("/api/replay/step").status_code == 400

    def test_moves_are_blocked_during_a_replay(self, tmp_path, monkeypatch):
        monkeypatch.setattr(app_module.session, "recordings_dir", tmp_path)
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "record": True})
        self.client.post("/api/replay/start")
        move = self.client.post("/api/move", json={
            "fromRow": 3, "fromCol": 1, "toRow": 3, "toCol": 3})
        assert move.status_code == 400
        assert self.client.post("/api/randomize").status_code == 400

    def test_new_game_ends_a_replay(self, tmp_path, monkeypatch):
        monkeypatch.setattr(app_module.session, "recordings_dir", tmp_path)
        self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "record": True})
        self.client.post("/api/replay/start")
        data = self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english"}).get_json()
        assert data["replay"] is None

    def test_state_reports_whether_the_game_is_being_recorded(self, tmp_path, monkeypatch):
        monkeypatch.setattr(app_module.session, "recordings_dir", tmp_path)
        plain = self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english"}).get_json()
        assert plain["recording"] is False
        recorded = self.client.post("/api/new-game", json={
            "size": "7", "boardType": "english", "record": True}).get_json()
        assert recorded["recording"] is True
