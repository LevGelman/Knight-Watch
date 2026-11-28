# ♞ Knight Watch
Daily Chess.com and Lichess stats -> static GitHub Pages site (EN / עברית / RU).

1. Edit `users.json` and the `User-Agent` in `scripts/fetch.py`.
2. Push to a **public** repo (free Actions minutes).
3. Settings -> Pages -> Source: **GitHub Actions**.
4. Actions tab -> knight-watch -> Run workflow. No secrets needed: the Chess.com and Lichess public APIs have no auth.

Every username in `users.json` is looked up on both sites. A user missing on one site is skipped there; a username found on both gets two separate rows, marked by the Source column. Chess.com data is stored in `data/`, Lichess data in `data/lichess/`.

The workflow is scheduled for 03:17 UTC daily on the default branch. GitHub Actions can delay scheduled runs.

Local preview: `python scripts/fetch.py && python scripts/build.py` then open `site/index.html`.
