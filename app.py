import os
from pathlib import Path
from typing import Literal

import chess
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import chess_engine as engine

app = FastAPI(title="AI Chess Master")


class Game(BaseModel):
    # The browser holds the game; the server is stateless (required on Vercel).
    moves: list[str] = Field(default_factory=list, max_length=1200)
    level: Literal["Easy", "Medium", "Hard"] = "Medium"


def load(moves):
    board = chess.Board()
    for text in moves:
        try:
            move = chess.Move.from_uci(text)
        except ValueError:
            raise HTTPException(400, f"Invalid move: {text}")
        if move not in board.legal_moves:
            raise HTTPException(400, f"Illegal move: {text}")
        board.push(move)
    return board


def state(board):
    replay, history = chess.Board(), []
    for move in board.move_stack:
        history.append(replay.san(move))
        replay.push(move)
    over = board.is_game_over(claim_draw=True)
    white, black = engine.captured(board)
    return {
        "moves": [m.uci() for m in board.move_stack],
        "pieces": {chess.square_name(s): p.symbol() for s, p in board.piece_map().items()},
        "legal": [] if over else [m.uci() for m in board.legal_moves],
        "turn": "White" if board.turn else "Black",
        "check": chess.square_name(board.king(board.turn)) if board.is_check() else None,
        "over": over,
        "status": engine.status(board),
        "history": history,
        "captured": {"white": white, "black": black},
    }


@app.post("/api/state")
def get_state(game: Game):
    return state(load(game.moves))


@app.post("/api/ai")
def ai(game: Game):
    board = load(game.moves)
    if board.is_game_over(claim_draw=True):
        return state(board)
    move, stats = engine.ai_move(board, game.level)
    if move:
        board.push(move)
    return {**state(board), "stats": stats}


@app.post("/api/analyse")
def analyse(game: Game):
    return {"text": engine.analyse(load(game.moves))}


# Vercel serves public/ from its CDN; this mount is only for local runs.
if not os.getenv("VERCEL"):
    app.mount("/", StaticFiles(directory=Path(__file__).parent / "public", html=True))
