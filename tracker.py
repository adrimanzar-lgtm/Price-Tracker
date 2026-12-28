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
            url TEXT NOT NULL UNIQUE
        )
    """)
    conn.commit()
    conn.close()

def add_product(url):
    conn = sqlite3.connect("prices.db")
    conn.execute("INSERT OR IGNORE INTO products (url) VALUES (?)", (url,))
    conn.commit()
    conn.close()


def get_products():
    conn = sqlite3.connect("prices.db")
    rows = conn.execute("SELECT id, url FROM products ORDER BY id").fetchall()
    conn.close()
    return rows

def get_price(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    page = BeautifulSoup(response.content, "html.parser")
    if page.select_one(".price_color") is None:
        raise ValueError("No price found on that page for this website")
    return Decimal((page.select_one(".price_color").text)[1:]) #gets rid of the first char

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



if __name__ == "__main__":
    init_db()
    URL = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"

