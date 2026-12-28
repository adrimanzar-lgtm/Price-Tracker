import requests
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal
from bs4 import BeautifulSoup



def get_price(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    page = BeautifulSoup(response.content, "html.parser")
    if page.select_one(".price_color") is None:
        raise ValueError("No price found on that page for this website")
    return Decimal((page.select_one(".price_color").text)[1:]) #gets rid of the first char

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

def get_history(url):
    conn = sqlite3.connect("prices.db")
    rows = conn.execute(
        "SELECT price_pence, checked_at FROM prices WHERE url = ? ORDER BY checked_at",
        (url,),
    ).fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    URL = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
    price = get_price(URL)
    save_price(URL, price)
    print("Saved", price)
    for price_pence, checked_at in get_history(URL):
        print(checked_at, f"£{price_pence / 100:.2f}")

