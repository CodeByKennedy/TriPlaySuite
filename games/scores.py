import os
import json

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
SCORES_FILE = os.path.join(DATA_DIR, "scores.json")


def _ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)


def _load_scores():
    _ensure_data_dir()
    if not os.path.exists(SCORES_FILE):
        return {}
    try:
        with open(SCORES_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_scores(data):
    _ensure_data_dir()
    with open(SCORES_FILE, "w") as f:
        json.dump(data, f, indent=2)


def _default_user():
    return {
        "tic_tac_toe": {
            "wins": 0,
            "losses": 0,
            "ties": 0,
            "games_played": 0
        },
        "rng_guesser": {
            "best_score": None,
            "games_played": 0
        },
        "chess": {
            "wins": 0,
            "losses": 0,
            "games_played": 0
        }
    }


def ensure_user(username: str):
    data = _load_scores()
    if username not in data:
        data[username] = _default_user()
        _save_scores(data)


def get_user_scores(username: str):
    data = _load_scores()
    user = data.get(username)
    if not user:
        user = _default_user()
        data[username] = user
        _save_scores(data)
    return user


def get_all_scores():
    """Return dict of all users and their stats."""
    return _load_scores()


def update_tictactoe(username: str, result: str):
    """
    result: 'win', 'loss', or 'tie'
    """
    data = _load_scores()
    user = data.setdefault(username, _default_user())
    stats = user["tic_tac_toe"]
    stats["games_played"] += 1
    if result == "win":
        stats["wins"] += 1
    elif result == "loss":
        stats["losses"] += 1
    elif result == "tie":
        stats["ties"] += 1
    _save_scores(data)


def update_rng(username: str, score: int):
    """
    score: numeric score from the RNG game.
    """
    data = _load_scores()
    user = data.setdefault(username, _default_user())
    stats = user["rng_guesser"]
    stats["games_played"] += 1
    if stats["best_score"] is None or score > stats["best_score"]:
        stats["best_score"] = score
    _save_scores(data)


def update_chess(username: str, result: str):
    """
    result: 'win' or 'loss' (only vs AI)
    """
    data = _load_scores()
    user = data.setdefault(username, _default_user())
    stats = user["chess"]
    stats["games_played"] += 1
    if result == "win":
        stats["wins"] += 1
    elif result == "loss":
        stats["losses"] += 1
    _save_scores(data)
