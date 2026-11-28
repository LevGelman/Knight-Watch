
import json
import re
from pathlib import Path
from datetime import date, datetime, timedelta

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def _extract_unique_dates(row_texts):
    date_pattern = (
        r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
        r"\s+(?:0?[1-9]|[12]\d|3[01]),\s+\d{4}\b"
    )
    unique_dates = list(
        dict.fromkeys(
            date
            for row_text in row_texts
            for date in re.findall(date_pattern, row_text)
        )
    )
    today = date.today()
    earliest_date = today - timedelta(days=7)
    return [
        date_text
        for date_text in unique_dates
        if earliest_date
        <= datetime.strptime(date_text, "%b %d, %Y").date()
        <= today
    ]


def _save_puzzle_data(username, puzzle_dates, data_directory=None):
    """puzzle_dates: date objects or "Nov 28, 2026" style strings."""
    today = date.today()
    dates_with_puzzles = {
        datetime.strptime(puzzle_date, "%b %d, %Y").date()
        if isinstance(puzzle_date, str)
        else puzzle_date
        for puzzle_date in puzzle_dates
    }
    if data_directory is None:
        data_directory = Path(__file__).resolve().parent.parent / "data"
    data_directory = Path(data_directory)
    data_directory.mkdir(parents=True, exist_ok=True)
    output_path = _find_puzzle_file(data_directory, username)
    previous_status = _load_previous_status(output_path)

    # Rolling window: today-7 .. today. Dates older than that fall out.
    # The HTML only lists the most recent puzzles, so a day already flagged 1
    # can be missing from it; a recorded 1 is therefore never downgraded.
    daily_status = {}
    for days_ago in range(7, -1, -1):
        day = today - timedelta(days=days_ago)
        key = day.isoformat()
        daily_status[key] = int(
            day in dates_with_puzzles or previous_status.get(key, 0) > 0
        )
    data = {"username": username, "dates": daily_status}

    output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return output_path


def _find_puzzle_file(data_directory, username):
    """Reuse the existing file even if its name differs in letter case."""
    file_name = f"{username}_puzzle.json"
    for existing in data_directory.glob("*_puzzle.json"):
        if existing.name.lower() == file_name.lower():
            return existing
    return data_directory / file_name


def _load_previous_status(path):
    try:
        dates = json.loads(path.read_text(encoding="utf-8")).get("dates", {})
    except (FileNotFoundError, json.JSONDecodeError, AttributeError):
        return {}
    return dates if isinstance(dates, dict) else {}



def _get_puzzle_info(username):
    url = f"https://www.chess.com/member/{username}/stats/puzzles/recent-puzzles"
    options = webdriver.ChromeOptions()
    options.add_argument("headless")
    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)
        rows = WebDriverWait(driver, 15).until(
            lambda browser: browser.find_elements(
                By.XPATH, "//tr[.//a[contains(@href, '/puzzles/problem/')]]"
            )
        )
        return _extract_unique_dates(row.text for row in rows)
    finally:
        driver.quit()

# if __name__ == "__main__":
#     username = "SirSplenish"
#     puzzle_dates = GetPuzzleInfo(username)
#     print(*puzzle_dates, sep="\n")
#     output_path = _save_puzzle_data(username, puzzle_dates)
#     print(f"Saved puzzle data to {output_path}")