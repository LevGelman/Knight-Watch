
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


def _save_puzzle_data(username, puzzle_dates):
    today = date.today()
    dates_with_puzzles = {
        datetime.strptime(date_text, "%b %d, %Y").date()
        for date_text in puzzle_dates
    }
    daily_status = {
        (today - timedelta(days=days_ago)).isoformat(): int(
            today - timedelta(days=days_ago) in dates_with_puzzles
        )
        for days_ago in range(7, -1, -1)
    }
    data = {"username": username, "dates": daily_status}

    data_directory = Path(__file__).resolve().parent.parent / "data"
    data_directory.mkdir(parents=True, exist_ok=True)
    output_path = data_directory / f"{username}_puzzle.json"
    output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return output_path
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