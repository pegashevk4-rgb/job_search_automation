# hh_client.py
import requests

BASE_URL = "https://api.hh.ru/vacancies"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

def fetch_vacancies(text: str, area: int, per_page: int = 20, page: int = 0):
    params = {
        "text": text,
        "area": area,
        "per_page": per_page,
        "page": page,
    }
    resp = requests.get(BASE_URL, params=params, headers=HEADERS)
    try:
        resp.raise_for_status()
    except requests.HTTPError as e:
        print("Ошибка при запросе к HH API")
        print("URL:", resp.url)
        print("Статус:", resp.status_code)
        print("Тело ответа:", resp.text[:500])
        raise
    data = resp.json()
    return data.get("items", [])

def get_vacancy_description(api_url: str) -> str:
    """
    api_url — это field 'url' из items (API-ссылка, не alternate_url).
    Берём оттуда подробное описание.
    """
    resp = requests.get(api_url, headers=HEADERS)
    resp.raise_for_status()
    data = resp.json()
    # 'description' приходит в HTML; на старте можно использовать как есть
    return data.get("description", "")