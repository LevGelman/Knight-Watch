# ♞ Knight Watch
Daily Chess.com and Lichess stats -> static GitHub Pages site (EN / עברית / RU).

https://levgelman.github.io/Knight-Watch/

Every username in `users.json` is looked up on both sites. A user missing on one site is skipped there; a username found on both gets two separate rows, marked by the Source column. Chess.com data is stored in `data/`, Lichess data in `data/lichess/`.

Local preview: `python scripts/fetch.py && python scripts/build.py` then open `site/index.html`.
