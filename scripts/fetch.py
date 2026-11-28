"""Fetch Chess.com public stats for every user in users.json and append a snapshot."""
import argparse
import json, time, pathlib, datetime as dt, requests
# Chess.com asks for a descriptive User-Agent. EDIT THIS.
UA = {"User-Agent": "knight-watch-bot (github.com/LevGelman/knight-watch; contact: lev.gelman@gmail.com)"}
API = "https://api.chess.com/pub/player/"
DATA = pathlib.Path("data")
DATA.mkdir(exist_ok=True)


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


def main(skip_puzzles=False):
    if not skip_puzzles:
        import puzzles

    cfg = json.loads(pathlib.Path("users.json").read_text("utf-8"))
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    for u in cfg["users"]:
        name = u["username"].lower()
        try:
            p, s = get(API + name), get(API + name + "/stats")
        except requests.RequestException as e:
            print(f"skip {name}: {e}")
            continue
        f = DATA / f"{name}.json"
        doc = json.loads(f.read_text("utf-8")) if f.exists() else {"history": []}
        doc["profile"] = {k: p.get(k) for k in ("avatar", "name", "title", "followers", "last_online")}
        doc["profile"]["username"] = p.get("username", name)
        doc["history"].append({
            "t": now,
            "modes": {k: mode(s, "chess_" + k) for k in ("rapid", "blitz", "bullet", "daily")},
            "rush": s.get("puzzle_rush", {}).get("best", {}).get("score"),
        })
        f.write_text(json.dumps(doc, ensure_ascii=False), "utf-8")
        if not skip_puzzles:
            puzzle_dates = puzzles._get_puzzle_info(name)
            print(*puzzle_dates, sep="\n")
            output_path = puzzles._save_puzzle_data(name, puzzle_dates)
            print(f"Saved puzzle data to {output_path}")
        time.sleep(0.5)
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-puzzles", action="store_true", help="Use existing puzzle data files.")
    main(skip_puzzles=parser.parse_args().skip_puzzles)
