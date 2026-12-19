"""Book price scraper.

Scrapes books.toscrape.com (a site built for scraping practice) and stores
every run in a SQLite database so prices can be tracked over time.

Usage:
    python scraper.py              # scrape 5 pages
    python scraper.py --pages 20   # scrape 20 pages
"""

import argparse
import re
import sqlite3
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
DB_NAME = "books.db"
HEADERS = {"User-Agent": "Mozilla/5.0 (educational scraping project)"}
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            price REAL NOT NULL,
            rating INTEGER,
            in_stock INTEGER,
            scraped_at TEXT NOT NULL
        )
        """
    )
    conn.commit()


def parse_page(html: str, page_url: str, scraped_at: str) -> list[tuple]:
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    for book in soup.select("article.product_pod"):
        link = book.h3.a
        title = link["title"]
        url = requests.compat.urljoin(page_url, link["href"])
        price = float(re.sub(r"[^\d.]", "", book.select_one("p.price_color").text))
        rating_word = book.select_one("p.star-rating")["class"][1]
        rating = RATING_MAP.get(rating_word)
        in_stock = int("In stock" in book.select_one("p.availability").text)
        rows.append((title, url, price, rating, in_stock, scraped_at))
    return rows


def scrape(max_pages: int, delay: float = 1.0) -> list[tuple]:
    scraped_at = datetime.now().isoformat(timespec="seconds")
    all_rows = []
    for page in range(1, max_pages + 1):
        url = BASE_URL.format(page)
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
        except requests.RequestException as exc:
            print(f"Request failed on page {page}: {exc}")
            break
        if response.status_code == 404:
            print(f"Page {page} not found, stopping.")
            break
        response.raise_for_status()
        response.encoding = "utf-8"
        rows = parse_page(response.text, url, scraped_at)
        all_rows.extend(rows)
        print(f"Page {page}: {len(rows)} books")
        time.sleep(delay)  # be polite to the server
    return all_rows


def save(rows: list[tuple]) -> None:
    with sqlite3.connect(DB_NAME) as conn:
        init_db(conn)
        conn.executemany(
            "INSERT INTO price_history (title, url, price, rating, in_stock, scraped_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            rows,
        )
    print(f"Saved {len(rows)} rows to {DB_NAME}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape book prices into SQLite")
    parser.add_argument("--pages", type=int, default=5, help="number of pages to scrape")
    args = parser.parse_args()

    data = scrape(args.pages)
    if data:
        save(data)
    else:
        print("No data scraped.")
