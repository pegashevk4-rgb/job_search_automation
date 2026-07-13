# storage.py
import csv
from pathlib import Path

CSV_PATH = Path("vacancies_raw.csv")

HEADERS = ["URL", "Название", "Компания", "Резюме", "Сопроводительное письмо"]

def load_existing(csv_path: Path = CSV_PATH):
    if not csv_path.exists():
        return []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def is_duplicate(candidate: dict, existing_rows: list[dict]) -> bool:
    url = candidate["URL"].strip()
    title = candidate["Название"].strip().lower()
    company = candidate["Компания"].strip().lower()

    for row in existing_rows:
        r_url = (row.get("URL") or "").strip()
        r_title = (row.get("Название") or "").strip().lower()
        r_company = (row.get("Компания") or "").strip().lower()

        # уже был такой URL
        if r_url == url:
            return True

        # совпадает название и компания
        if r_title == title and r_company == company:
            return True

    return False

def append_row(row: dict, csv_path: Path = CSV_PATH):
    file_exists = csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)