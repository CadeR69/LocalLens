import math

from fastapi import (
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Query,
    Response,
)
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import database
from matching import matches, miles_between

# No CORS headers, on purpose. The extension gets in through host_permissions
# in manifest.json, and other websites can't read this server's answers.
app = FastAPI()
database.init_db()
app.mount(
    "/owner",
    StaticFiles(directory="owner", html=True),
)
app.mount(
    "/practice",
    StaticFiles(directory="practice", html=True),
)


@app.get("/")
def home():
    return {"message": "LocalLens is running"}


@app.get("/api/search")
def search(
    response: Response,
    q: str = Query(min_length=1, max_length=300),
    lat: float = Query(ge=-90, le=90),
    lon: float = Query(ge=-180, le=180),
    radius_miles: float = Query(default=10, gt=0, le=100),
):
    # For 5 minutes, Chrome can reuse this answer instead of asking again.
    response.headers["Cache-Control"] = "private, max-age=300"
    # Only load shops in a square around the shopper, as big as the distance
    # they picked. The exact distance is checked below.
    north = radius_miles / 69
    east = north / math.cos(math.radians(lat))
    rows = database.run(
        """
        SELECT stores.name AS store,
               address, lat, lon,
               items.name AS item,
               price_cents, quantity, updated_at
        FROM items
        JOIN stores
        ON stores.id = items.store_id
        WHERE lat BETWEEN ? AND ?
        AND lon BETWEEN ? AND ?
    """,
        [lat - north, lat + north, lon - east, lon + east],
    )

    results = []
    for result in rows:
        if not matches(result["item"], q):
            continue
        miles = miles_between(lat, lon, result["lat"], result["lon"])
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
    return database.run(
        """
        SELECT id, name, price_cents, quantity
        FROM items
        WHERE store_id = ?
        ORDER BY name
    """,
        [store],
    )


class Item(BaseModel):
    name: str = Field(pattern=r"\w", max_length=200)
    price_cents: int = Field(ge=0, le=10_000_000)
    quantity: int = Field(ge=0, le=1_000_000)


@app.post("/api/inventory", status_code=201)
def add_item(
    item: Item,
    store: int = Depends(find_store),
):
    added = database.run(
        """
        INSERT INTO items
        (store_id, name, price_cents, quantity, updated_at)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        RETURNING id
    """,
        [
            store,
            item.name,
            item.price_cents,
            item.quantity,
        ],
    )
    return added[0]


@app.put("/api/inventory/{item_id}")
def change_item(
    item_id: int,
    item: Item,
    store: int = Depends(find_store),
):
    changed = database.run(
        """
        UPDATE items
        SET name = ?, price_cents = ?, quantity = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND store_id = ?
        RETURNING id
    """,
        [
            item.name,
            item.price_cents,
            item.quantity,
            item_id,
            store,
        ],
    )
    if not changed:
        raise HTTPException(404, "Not in your store")
    return changed[0]


@app.delete("/api/inventory/{item_id}")
def remove_item(
    item_id: int,
    store: int = Depends(find_store),
):
    removed = database.run(
        """
        DELETE FROM items
        WHERE id = ? AND store_id = ?
        RETURNING id
    """,
        [item_id, store],
    )
    if not removed:
        raise HTTPException(404, "Not in your store")
    return removed[0]