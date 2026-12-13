from fastapi import (
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Query,
)

import database
from matching import matches, miles_between

app = FastAPI()


@app.get("/")
def home():
    return {"message": "LocalLens is running"}


@app.get("/api/search")
def search(
    q: str = Query(min_length=1, max_length=300),
    lat: float = Query(ge=-90, le=90),
    lon: float = Query(ge=-180, le=180),
    radius_miles: float = Query(default=10, gt=0, le=100),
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


def find_store(x_store_key: str = Header(default="")):
    stores = database.run(
        "SELECT id FROM stores WHERE key_hash = ?",
        [database.hash_key(x_store_key)],
    )
    if not stores:
        raise HTTPException(401, "Wrong store key")
    return stores[0]["id"]


@app.get("/api/inventory")
def list_items(store: int = Depends(find_store)):
    return database.run("""
        SELECT id, name, price_cents, quantity
        FROM items
        WHERE store_id = ?
        ORDER BY name
    """, [store])