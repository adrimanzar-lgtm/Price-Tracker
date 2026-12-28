from fastapi import FastAPI
from tracker import get_history, get_price, save_price

app = FastAPI()

@app.get("/history")
def history(url: str):
    rows = get_history(url)
    return [
        {"price_pence": price_pence, "checked_at": checked_at}
        for price_pence, checked_at in rows
    ]

@app.post("/check")
def check(url: str):
    price = get_price(url)
    save_price(url, price)
    return {"url": url,"price_pence": int(price * 100)}




