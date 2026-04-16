# parser.py
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin

from database import save_news


def parse_news(url: str):
    try:
        response = requests.get(url)
        response.raise_for_status()
    except Exception as e:
        print(f"Помилка завантаження сайту: {e}")
        return []

    html = response.text
    soup = BeautifulSoup(html, "html.parser")

    # Поки що універсальний варіант: беремо всі <a>
    links = soup.find_all("a")

    today = datetime.now().strftime("%Y-%m-%d")
    results = []

    for a in links:
        title = a.get_text(strip=True)
        href = a.get("href")

        if not title or not href:
            continue

        # Формуємо повний URL
        full_url = urljoin(url, href)

        # Тут можна зробити більш розумну фільтрацію за датою,
        # але для прикладу залишимо спрощено
        if "202" in full_url or today in full_url:
            save_news(title, full_url)
            results.append((title, full_url))

    return results