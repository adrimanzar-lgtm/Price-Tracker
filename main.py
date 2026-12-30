import requests
from fastapi import FastAPI, HTTPException
from tracker import add_product, get_history, get_price, get_products_with_prices, init_db, save_price, get_details, check_all
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler


def scheduled_check():
    print("Scheduled check:", check_all())

@asynccontextmanager
async def lifespan(app):
    init_db()
    scheduler = BackgroundScheduler()
    scheduler.add_job(scheduled_check, "interval", seconds=120)
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)
init_db()

@app.get("/history")
def history(url: str):
    rows = get_history(url)
    return [
        {"price_pence": price_pence, "checked_at": checked_at}
        for price_pence, checked_at in rows
    ]

@app.post("/check")
def check(url: str):
    try:
        price = get_price(url)
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Could not fetch that page")
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    save_price(url, price)
    return {"url": url,"price_pence": int(price * 100)}

@app.post("/products")
def create_product(url: str):
    try:
        name, price = get_details(url)
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Could not fetch that page")
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))
    add_product(url, name)
    save_price(url, price)
    return {"url": url, "name": name, "price_pence": int(price * 100)}


@app.get("/products")
def list_products():
    return [
        {"id": product_id, "url": url, "name": name, "latest_price_pence": price_pence}
        for product_id, url, name, price_pence in get_products_with_prices()
    ]

@app.post("/check-all")
def check_all_products():
    return check_all()
