import requests
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal
from bs4 import BeautifulSoup

URL = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"

def get_price(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    page = BeautifulSoup(response.content, "html.parser")
    return Decimal((page.select_one(".price_color").text)[1:]) #gets rid of the first charw

def save_price(url, price):
    conn = sqlite3.connect("prices.db")  # creates the file if it doesn't exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS prices (
            id INTEGER PRIMARY KEY,
            url TEXT NOT NULL,
            price_pence INTEGER NOT NULL,
            checked_at TEXT NOT NULL
        )
    """)
    conn.execute(
        "INSERT INTO prices (url, price_pence, checked_at) VALUES (?, ?, ?)",
        (url, int(price * 100), datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    price = get_price(URL)
    save_price(URL, price)
    print("Saved", price)


