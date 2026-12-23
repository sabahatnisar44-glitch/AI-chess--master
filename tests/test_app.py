from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def post(path, moves=(), level="Easy"):
    return client.post("/api/" + path, json={"moves": list(moves), "level": level})


def test_start_and_illegal_move():
    assert len(post("state").json()["legal"]) == 20
    assert post("state", ["e2e5"]).status_code == 400


def test_checkmate():
    d = post("state", "f2f3 e7e5 g2g4 d8h4".split()).json()
    assert d["over"] and "Black wins" in d["status"]


def test_stalemate():
    moves = ("e2e3 a7a5 d1h5 a8a6 h5a5 h7h5 h2h4 a6h6 a5c7 f7f6 c7d7 e8f7 "
             "d7b7 d8d3 b7b8 d3h7 b8c8 f7g6 c8e6").split()
    assert "stalemate" in post("state", moves).json()["status"]


def test_threefold():
    d = post("state", "g1f3 g8f6 f3g1 f6g8".split() * 2).json()
    assert d["over"] and "threefold" in d["status"]


def test_all_promotions():
    moves = "a2a4 b7b5 a4b5 a7a6 b5a6 c8b7 a6b7 b8c6".split()
    legal = post("state", moves).json()["legal"]
    assert {"b7a8" + p for p in "qrbn"} <= set(legal)
    for p in "qrbn":
        assert post("state", moves + ["b7a8" + p]).json()["pieces"]["a8"] == p.upper()


def test_ai_levels_and_analyse():
    for level in ("Easy", "Medium", "Hard"):
        assert len(post("ai", level=level).json()["moves"]) == 1
    assert "Suggested move" in post("analyse").json()["text"]
