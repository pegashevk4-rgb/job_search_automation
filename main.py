# main.py
from pathlib import Path
from dotenv import load_dotenv
import os
import re
import time

from storage import load_existing, is_duplicate, append_row
# from ollama_client import generate_cover_letter  # выключаем Ollama
from hh_scraper import fetch_vacancy_page, parse_vacancy
from search_page_scraper import fetch_search_page, extract_vacancy_urls_from_search

load_dotenv()

SEARCH_URL = os.getenv("SEARCH_URL")

MODE = os.getenv("MODE", "qa_auto")  # qa_auto / python_ai / manual_qa

RESUME_QA_AUTO = os.getenv("RESUME_QA_AUTO", "QA Automation Python")
RESUME_PYTHON_AI = os.getenv("RESUME_PYTHON_AI", "Junior Python-разработчик / AI-автоматизатор (QA-бэкграунд)")
RESUME_MANUAL_QA = os.getenv("RESUME_MANUAL_QA", "Инженер по тестированию (Manual QA)")


def get_resume_code() -> str:
    if MODE == "qa_auto":
        return RESUME_QA_AUTO
    if MODE == "python_ai":
        return RESUME_PYTHON_AI
    if MODE == "manual_qa":
        return RESUME_MANUAL_QA
    return RESUME_QA_AUTO


# ---------- ФИЛЬТР ДЛЯ НОРМАЛЬНЫХ ВАКАНСИЙ ----------

BLOCK = [
    "оператор чат-поддержки",
    "чат-поддержки",
    "оператор поддержки",
    "специалист поддержки пользователей",
    "специалист на чат",
    "чат-менеджер",
    "оператор чата",
    "контент-менеджер",
    "ассистент",
    "специалист по работе с документами",
    "менеджер по закупкам",
    "подбору персонала",
    "рекрутер",
    "hr-специалист",
    "менеджер по обучению и развитию персонала",
    "младший менеджер проектов",
    "помощник менеджера",
]


TECH_WORDS = [
    "qa",
    "тестировщик",
    "тестирование",
    "test",
    "quality assurance",
    "qa engineer",
    "автотест",
    "automation",
    "автоматизац",
    "python",
    "разработчик",
    "программист",
    "junior",
    "стажер",
    "стажёр",
    "intern",
    "html",
    "верстальщик",
]



def is_suitable_for_qa_auto(title: str, description: str) -> bool:
    text = (title + " " + description).lower()

    if any(bad in text for bad in BLOCK):
        return False

    if not any(word in text for word in TECH_WORDS):
        return False

    return True


# ---------- ОСНОВНАЯ ЛОГИКА ----------

def main():
    if not SEARCH_URL:
        print("SEARCH_URL не задан в .env")
        return

    resume_code = get_resume_code()
    print(f"Режим: {MODE}, резюме: {resume_code}")
    print(f"Базовый URL поиска: {SEARCH_URL}")

    existing = load_existing()
    added = 0
    skipped_duplicates = 0
    skipped_not_suitable = 0
    failed = 0

    # ПАГИНАЦИЯ: если хочешь несколько страниц
    # Пока сделаем, например, первые 3 страницы (page=0,1,2).
    # Когда всё ок — увеличишь до нужного числа.
    PAGES = 10

    all_vacancy_urls = []

    for page in range(PAGES):
        if page == 0:
            search_url = SEARCH_URL
        else:
            if re.search(r"(?<=\?|&)page=\d+", search_url):
                search_url = re.sub(r"(?<=\?|&)page=\d+", f"page={page}", search_url)
            else:
                sep = "&" if "?" in search_url else "?"
                search_url = f"{search_url}{sep}page={page}"

        print(f"\n=== Страница поиска {page}: {search_url}")
        try:
            search_html = fetch_search_page(search_url)
            vacancy_urls = extract_vacancy_urls_from_search(search_html, search_url)
        except Exception as e:
            print(f"Ошибка при парсинге страницы поиска {search_url}: {e}")
            continue

        print(f"Найдено вакансий на странице поиска: {len(vacancy_urls)}")
        for u in vacancy_urls[:10]:
            print("  ->", u)

        all_vacancy_urls.extend(vacancy_urls)
        time.sleep(2)

    print(f"\nВсего собрали ссылок на вакансии (до фильтра): {len(all_vacancy_urls)}")

    for url in all_vacancy_urls:
        if is_duplicate({"URL": url, "Название": "", "Компания": "", "Резюме": resume_code, "Сопроводительное письмо": ""}, existing):
            skipped_duplicates += 1
            continue

        try:
            html = fetch_vacancy_page(url)
            parsed = parse_vacancy(html)
        except Exception as e:
            print(f"Ошибка при парсинге вакансии {url}: {e}")
            failed += 1
            continue

        title = parsed["title"]
        company = parsed["company"]
        description = parsed["description"]

        if not title or not company:
            print(f"Не удалось вытащить название/компанию для {url}, пропускаю.")
            failed += 1
            continue

        # Проверяем дубликат после получения названия и компании
        if is_duplicate({"URL": url, "Название": title, "Компания": company, "Резюме": resume_code, "Сопроводительное письмо": ""}, existing):
            skipped_duplicates += 1
            continue

        # ФИЛЬТР ПО QA/AUTOMATION/PYTHON
        if not is_suitable_for_qa_auto(title, description):
            print(f"[SKIP] Не подходит под QA Auto Python: {title}")
            skipped_not_suitable += 1
            continue

        # Ollama выключена: вместо письма пока пусто или шаблонная фраза
        cover_letter = ""

        row = {
            "URL": url,
            "Название": title,
            "Компания": company,
            "Резюме": resume_code,
            "Сопроводительное письмо": cover_letter,
        }

        append_row(row)
        existing.append(row)
        added += 1
        time.sleep(2)

    print(
        f"\nГотово. "
        f"Добавлено новых: {added}, "
        f"пропущено как дубликаты: {skipped_duplicates}, "
        f"пропущено как не подходящие: {skipped_not_suitable}, "
        f"ошибок: {failed}"
    )


if __name__ == "__main__":
    main()