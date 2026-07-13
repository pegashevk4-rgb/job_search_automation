# hh_scraper.py
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

def fetch_vacancy_page(url: str) -> str:
    resp = requests.get(url, headers=HEADERS)
    resp.raise_for_status()
    return resp.text

def parse_vacancy(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    # Название вакансии
    title = ""
    title_tag = soup.find("h1", attrs={"data-qa": "vacancy-title"})
    if not title_tag:
        # fallback, если вдруг data-qa поменяют
        title_tag = soup.find("h1")
    if title_tag:
        title = title_tag.get_text(strip=True)

    # Название компании
    company = ""
    company_tag = soup.find("a", attrs={"data-qa": "vacancy-company-name"})
    if not company_tag:
        # fallback по старому пути
        employer_block = soup.find("div", attrs={"data-qa": "vacancy-company"})
        if employer_block:
            a = employer_block.find("a")
            if a:
                company_tag = a
    if company_tag:
        company = company_tag.get_text(strip=True)

    # Описание вакансии
    description_text = ""
    desc_block = soup.find(attrs={"data-qa": "vacancy-description"})
    if desc_block:
        description_text = desc_block.get_text(separator="\n", strip=True)

    return {
        "title": title,
        "company": company,
        "description": description_text,
    }
