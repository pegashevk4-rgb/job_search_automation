# search_page_scraper.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

def fetch_search_page(url: str) -> str:
    resp = requests.get(url, headers=HEADERS)
    resp.raise_for_status()
    return resp.text

def extract_vacancy_urls_from_search(html: str, base_url: str = "") -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    urls = []
    base_domain = urlparse(base_url).scheme + "://" + urlparse(base_url).netloc if base_url else ""

    for a in soup.find_all("a"):
        href = a.get("href") or ""
        if "/vacancy/" not in href:
            continue
        if href.startswith("http"):
            full_url = href
        elif base_domain:
            full_url = urljoin(base_domain, href)
        else:
            continue
        if "hh.ru/vacancy/" in full_url and full_url not in urls:
            urls.append(full_url)

    return urls