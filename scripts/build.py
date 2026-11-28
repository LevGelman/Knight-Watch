"""Inject collected data into src/template.html -> site/index.html."""
import json, pathlib
from datetime import date, timedelta

cfg = json.loads(pathlib.Path("users.json").read_text("utf-8"))
data = pathlib.Path("data")
# Prefer the lowercase filename if both casings exist.
puzzle_files = {f.name.lower(): f for f in sorted(data.glob("*_puzzle.json"))}
users = []
for u in cfg["users"]:
    username = u["username"].lower()
    f = data / f"{username}.json"
    if f.exists():
        d = json.loads(f.read_text("utf-8"))
        d["tagline"] = u.get("tagline", "")
        puzzle_file = puzzle_files.get(f"{username}_puzzle.json")
        d["puzzleDates"] = json.loads(puzzle_file.read_text("utf-8"))["dates"] if puzzle_file else {}
        users.append(d)
latest = max((date.fromisoformat(day) for u in users for day in u["puzzleDates"]), default=None)
puzzle_week = [(latest - timedelta(days=offset)).isoformat() for offset in range(6, -1, -1)] if latest else []
payload = json.dumps({"users": users, "puzzleWeek": puzzle_week}, ensure_ascii=False).replace("</", "<\\/")
html = pathlib.Path("src/template.html").read_text("utf-8").replace("/*DATA*/null", payload)
out = pathlib.Path("site")
out.mkdir(exist_ok=True)
(out / "index.html").write_text(html, "utf-8")
print(f"built {len(users)} users")
