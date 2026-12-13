from fastapi import FastAPI

import database
from matching import matches, miles_between

app = FastAPI()


@app.get("/")
def home():
    return {"message": "LocalLens is running"}


@app.get("/api/search")
def search(
    q: str,
    lat: float,
    lon: float,
    radius_miles: float = 10,
):
    conn = database.connect()
    rows = conn.execute("""
        SELECT stores.name AS store,
               address, lat, lon,
               items.name AS item,
               price_cents, quantity
        FROM items
        JOIN stores
        ON stores.id = items.store_id
    """).fetchall()
    conn.close()

    results = []
    for row in rows:
        result = dict(row)
        if not matches(result["item"], q):
            continue
        miles = miles_between(
            lat, lon, result["lat"], result["lon"]
        )
        if miles > radius_miles:
            continue
        result["distance_miles"] = round(miles, 1)
        results.append(result)

    results.sort(key=lambda r: r["distance_miles"])
    return results