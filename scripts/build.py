"""Inject collected data into src/template.html -> site/index.html."""
import json, pathlib

cfg = json.loads(pathlib.Path("users.json").read_text("utf-8"))
users = []
for u in cfg["users"]:
    f = pathlib.Path("data") / f"{u['username'].lower()}.json"
    if f.exists():
        d = json.loads(f.read_text("utf-8"))
        d["tagline"] = u.get("tagline", "")
        users.append(d)
payload = json.dumps({"users": users}, ensure_ascii=False).replace("</", "<\\/")
html = pathlib.Path("src/template.html").read_text("utf-8").replace("/*DATA*/null", payload)
out = pathlib.Path("site")
out.mkdir(exist_ok=True)
(out / "index.html").write_text(html, "utf-8")
print(f"built {len(users)} users")
