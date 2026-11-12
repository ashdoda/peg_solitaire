from app import app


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