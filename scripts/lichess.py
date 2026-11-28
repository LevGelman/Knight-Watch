"""Lichess public API: the same profile / rating / puzzle data fetch.py collects from Chess.com."""
import datetime as dt

API = "https://lichess.org/api/user/"
# Our mode name -> Lichess perf key.
PERFS = {"rapid": "rapid", "blitz": "blitz", "bullet": "bullet", "daily": "correspondence"}


def _epoch(iso_text):
    if not iso_text:
        return None
    return int(dt.datetime.fromisoformat(iso_text.replace("Z", "+00:00")).timestamp())


def _mode(get, name, perf_key, perf):
    if not perf or not perf.get("games"):
        return None
    stat = get(f"{API}{name}/perf/{perf_key}").get("stat", {})
    count = stat.get("count", {})
    return {"r": perf.get("rating"),
            "d": _epoch(stat.get("playStreak", {}).get("lastDate")),
            "best": stat.get("highest", {}).get("int"),
            "w": count.get("win"), "l": count.get("loss"), "dr": count.get("draw")}


def fetch_user(get, name):
    """Return (profile, snapshot) in the Chess.com file shape, or None for a closed account.

    A missing user raises requests.HTTPError (404), like the Chess.com API does.
    """
    user = get(API + name)
    if user.get("disabled"):
        return None
    perfs = user.get("perfs", {})
    seen = user.get("seenAt")
    profile = {
        "avatar": None,
        "name": user.get("profile", {}).get("realName"),
        "title": user.get("title"),
        "followers": None,
        "last_online": seen // 1000 if seen else None,
        "username": user.get("username", name),
    }
    snapshot = {
        "modes": {mode: _mode(get, name, key, perfs.get(key)) for mode, key in PERFS.items()},
        "rush": None,
    }
    return profile, snapshot


def puzzle_dates(get, name):
    """UTC dates with at least one solved or failed puzzle, from the public activity feed."""
    dates = set()
    for entry in get(f"{API}{name}/activity"):
        score = entry.get("puzzles", {}).get("score", {})
        if score.get("win", 0) + score.get("loss", 0) + score.get("draw", 0) > 0:
            start = entry["interval"]["start"] / 1000
            dates.add(dt.datetime.fromtimestamp(start, dt.timezone.utc).date())
    return dates
