# Job Search Automation

Автоматизация поиска вакансий на hh.ru с помощью Python. Скрипт парсит вакансии по заданным критериям (Python, QA, удалёнка), собирает данные в структурированный вид и сохраняет в CSV/SQLite. Это сокращает время на поиск релевантных вакансий с часов до минут.

## Что делает проект

- Поиск вакансий на hh.ru по ключевым словам и фильтрам.
- Парсинг страниц с результатами поиска.
- Сохранение данных в CSV и базу данных (SQLite).
- Интеграция с hh.ru API для получения детальной информации о вакансиях.
- Возможность расширения под другие сайты (Avito, LinkedIn и др.).

## Технологии

- Python 3.13
- Библиотеки: `requests`, `beautifulsoup4`, `selenium`, `pandas`, `sqlite3`
- Окружение: `.env` для хранения токенов и настроек
- IDE: PyCharm

## Структура проекта

- `main.py` — точка входа, запуск всего пайплайна.
- `hh_client.py` — клиент для hh.ru API.
- `hh_scraper.py` — парсер страниц поиска hh.ru.
- `search_page_scraper.py` — парсер страниц с вакансиями.
- `storage.py` — сохранение данных в CSV и SQLite.
- `ollama_client.py` — интеграция с локальной LLM (Ollama) для анализа вакансий.
- `browser_login.py` — авторизация в браузере (Selenium).
- `requirements.txt` — зависимости Python.
- `.env` — переменные окружения (токены, URL).
- `vacancies.csv`, `vacancies_raw.csv` — выходные данные.

## Установка

1. Клонируй репозиторий:
   ```bash
   git clone https://github.com/pegashevk4-rgb/job_search_automation.git
   cd job_search_automation
   ```

2. Установи зависимости:
   ```bash
   pip install -r requirements.txt
   ```

3. Создай файл `.env` и заполни его:
HH_API_TOKEN=your_token_here
HH_URL=https://api.hh.ru/vacancies
OLLAMA_URL=http://localhost:11434

4. Запусти скрипт:
```bash
python main.py
```

## Пример использования

Скрипт ищет вакансии по запросу «Python QA», фильтрует по зарплате и опыту, сохраняет результаты в `vacancies.csv`.

```python
from hh_client import HHClient

client = HHClient()
vacancies = client.search_vacancies(text="Python QA", experience="noExperience", salary_from=50000)
print(f"Найдено вакансий: {len(vacancies)}")
```

## Результаты

- Сокращение времени на поиск вакансий: с 1–2 часов до 5–10 минут.
- Структурированные данные для дальнейшего анализа (фильтрация, сортировка, ML).
- Возможность масштабирования под другие платформы.

## Планы

- Добавить поддержку других сайтов (Avito, LinkedIn).
- Интеграция с Telegram-ботом для уведомлений о новых вакансиях.
- Анализ вакансий с помощью LLM (подбор по навыкам, оценка соответствия).

## Автор

Кирилл Пегашев  
Email: pegashev.k@yandex.ru  
Telegram: https://t.me/Kirill_A5  
Портфолио: https://docs.google.com/document/d/1Wg7BIvVeTliUVYxAwwCAQ7r_6ac5yy4BhFE5d4cbrzA/edit

---

## Лицензия

MIT License — свободное использование с указанием автора.
