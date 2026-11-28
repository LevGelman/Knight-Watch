# ♞ Knight Watch
Daily Chess.com stats -> static GitHub Pages site (EN / עברית / RU).

1. Edit `users.json` and the `User-Agent` in `scripts/fetch.py`.
2. Push to a **public** repo (free Actions minutes).
3. Settings -> Pages -> Source: **GitHub Actions**.
4. Actions tab -> knight-watch -> Run workflow. No secrets needed: the Chess.com public API has no auth.

The workflow is scheduled for 03:17 UTC daily on the default branch. GitHub Actions can delay scheduled runs.

Local preview: `python scripts/fetch.py && python scripts/build.py` then open `site/index.html`.
