"""Fetch Chess.com and Lichess public stats for every user in users.json and append a snapshot.

Each username is looked up on both sites independently. Chess.com data lives in
data/, Lichess data in data/lichess/, so the same username on both never mixes.
"""
import argparse
import json, time, pathlib, datetime as dt, requests

import lichess

# Chess.com asks for a descriptive User-Agent. EDIT THIS.
UA = {"User-Agent": "knight-watch-bot (github.com/LevGelman/knight-watch; contact: lev.gelman@gmail.com)"}
API = "https://api.chess.com/pub/player/"
DATA = pathlib.Path("data")
LICHESS_DATA = DATA / "lichess"
DATA.mkdir(exist_ok=True)
LICHESS_DATA.mkdir(exist_ok=True)


def get(url):
    r = requests.get(url, headers=UA, timeout=30)
    r.raise_for_status()
    return r.json()


def mode(s, k):
    m = s.get(k)
    if not m:
        return None
    rec, last = m.get("record", {}), m.get("last", {})
    return {"r": last.get("rating"), "d": last.get("date"),
            "best": m.get("best", {}).get("rating"),
            "w": rec.get("win"), "l": rec.get("loss"), "dr": rec.get("draw")}


def save_snapshot(directory, name, profile, snapshot, now):
    f = directory / f"{name}.json"
    doc = json.loads(f.read_text("utf-8")) if f.exists() else {"history": []}
    doc["profile"] = profile
    doc["history"].append({"t": now, **snapshot})
    f.write_text(json.dumps(doc, ensure_ascii=False), "utf-8")


def fetch_chesscom(name, now, puzzles):
    try:
        p, s = get(API + name), get(API + name + "/stats")
    except requests.RequestException as e:
        print(f"skip chess.com {name}: {e}")
        return
    profile = {k: p.get(k) for k in ("avatar", "name", "title", "followers", "last_online")}
    profile["username"] = p.get("username", name)
    save_snapshot(DATA, name, profile, {
        "modes": {k: mode(s, "chess_" + k) for k in ("rapid", "blitz", "bullet", "daily")},
        "rush": s.get("puzzle_rush", {}).get("best", {}).get("score"),
    }, now)
    if puzzles:
        try:
            puzzle_dates = puzzles._get_puzzle_info(name)
        except Exception as e:  # selenium timeout when the page lists no puzzles, driver errors
            print(f"skip chess.com puzzles {name}: {e!r}")
            return
        print(*puzzle_dates, sep="\n")
        output_path = puzzles._save_puzzle_data(name, puzzle_dates)
        print(f"Saved puzzle data to {output_path}")


def fetch_lichess(name, now, puzzles):
    try:
        found = lichess.fetch_user(get, name)
        if found is None:
            print(f"skip lichess {name}: account closed")
            return
        save_snapshot(LICHESS_DATA, name, *found, now)
        if puzzles:
            puzzle_dates = lichess.puzzle_dates(get, name)
            output_path = puzzles._save_puzzle_data(name, puzzle_dates, LICHESS_DATA)
            print(f"Saved puzzle data to {output_path}")
    except requests.RequestException as e:
        print(f"skip lichess {name}: {e}")


def main(skip_puzzles=False):
    puzzles = None
    if not skip_puzzles:
        import puzzles

    cfg = json.loads(pathlib.Path("users.json").read_text("utf-8"))
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    for u in cfg["users"]:
        name = u["username"].lower()
        fetch_chesscom(name, now, puzzles)
        fetch_lichess(name, now, puzzles)
        time.sleep(0.5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-puzzles", action="store_true", help="Use existing puzzle data files.")
    main(skip_puzzles=parser.parse_args().skip_puzzles)
