import requests
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal
from bs4 import BeautifulSoup


def init_db():
    conn = sqlite3.connect("prices.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS prices (
            id INTEGER PRIMARY KEY,
            url TEXT NOT NULL,
            price_pence INTEGER NOT NULL,
            checked_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            url TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_product(url, name):
    conn = sqlite3.connect("prices.db")
    conn.execute("INSERT OR IGNORE INTO products (url, name) VALUES (?, ?)", (url, name))
    conn.commit()
    conn.close()


def get_products():
    conn = sqlite3.connect("prices.db")
    rows = conn.execute("SELECT id, url, name FROM products ORDER BY id").fetchall()
    conn.close()
    return rows

def get_details(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    page = BeautifulSoup(response.content, "html.parser")
    price_tag = page.select_one(".price_color")
    if price_tag is None:
        raise ValueError("No price found on that page for this website")
    name = page.select_one("h1").text
    return name, Decimal(price_tag.text.replace("£", ""))


def get_price(url):
    name, price = get_details(url)
    return price

def save_price(url, price):
    conn = sqlite3.connect("prices.db")  # creates the file if it doesn't exist
    conn.execute(
        "INSERT INTO prices (url, price_pence, checked_at) VALUES (?, ?, ?)",
        (url, int(price * 100), datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()

def get_history(url):
    conn = sqlite3.connect("prices.db")
    rows = conn.execute(
        "SELECT price_pence, checked_at FROM prices WHERE url = ? ORDER BY checked_at",
        (url,),
    ).fetchall()
    conn.close()
    return rows

def check_all():
    results = []
    for product_id, url, name in get_products():
        try:
            price = get_price(url)
            save_price(url, price)
            results.append({"name": name, "price_pence": int(price * 100), "error": None})
        except Exception as error:
            results.append({"name": name, "price_pence": None, "error": str(error)})
    return results

def get_products_with_prices():
    conn = sqlite3.connect("prices.db")
    rows = conn.execute("""
        SELECT id, url, name,
            (SELECT price_pence FROM prices
             WHERE prices.url = products.url
             ORDER BY checked_at DESC
             LIMIT 1)
        FROM products
        ORDER BY id
    """).fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    init_db()
    URL = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"

