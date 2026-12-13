from pathlib import Path

from fastapi.testclient import TestClient

import database
from main import app
from matching import matches, miles_between

assert matches(
    "Cordless Drill",
    "DeWalt 20V Cordless Drill Driver Kit",
)
assert not matches("Cordless Drill", "Cordless Phone")
assert matches("Hammer", "Claw Hammer")
assert not matches("!!!", "Claw Hammer 16 oz")
assert miles_between(36, -88, 36, -88) == 0
assert 68 < miles_between(36, -88, 37, -88) < 70
assert matches("Cordless Drill", "drill")
client = TestClient(app)
bad = "/api/search?q=drill&lat=500&lon=-88"
assert client.get(bad).status_code == 422
Path("test.db").unlink(missing_ok=True)
database.DB_FILE = "test.db"
database.init_db()

for shop in ["dave", "smith"]:
    database.run(
        """
        INSERT INTO stores
        (name, address, lat, lon, key_hash)
        VALUES (?, '1 Test St', 36, -88, ?)
    """,
        [shop, database.hash_key(shop)],
    )

url = "/api/inventory"
dave = {"X-Store-Key": "dave"}
wrong = {"X-Store-Key": "guess"}

assert client.get(url).status_code == 401
assert client.get(url, headers=wrong).status_code == 401
assert client.get(url, headers=dave).json() == []
smith = {"X-Store-Key": "smith"}
saw = {"name": "Saw", "price_cents": 1999, "quantity": 2}

made = client.post(url, headers=dave, json=saw)
assert made.status_code == 201
saw_id = made.json()["id"]
saw_url = f"{url}/{saw_id}"

assert client.get(url, headers=smith).json() == []
sneaky = client.put(saw_url, headers=smith, json=saw)
assert sneaky.status_code == 404
sneaky = client.delete(saw_url, headers=smith)
assert sneaky.status_code == 404

saw["quantity"] = 1
client.put(saw_url, headers=dave, json=saw)
shelf = client.get(url, headers=dave).json()
assert shelf[0]["quantity"] == 1

database.run("UPDATE items SET updated_at = '2020-01-01'")
client.put(saw_url, headers=dave, json=saw)
near = "/api/search?q=saw&lat=36&lon=-88"
found = client.get(near)
assert found.json()[0]["updated_at"] > "2026"
assert "max-age" in found.headers["Cache-Control"]

north = "/api/search?q=saw&lat=36.29&lon=-88&radius_miles="
assert len(client.get(north + "25").json()) == 1
assert client.get(north + "10").json() == []
west = "/api/search?q=saw&lat=36&lon=-88.43&radius_miles=25"
assert len(client.get(west).json()) == 1

saw["price_cents"] = -1
refused = client.post(url, headers=dave, json=saw)
assert refused.status_code == 422

client.delete(saw_url, headers=dave)
assert client.get(url, headers=dave).json() == []
print("all tests passed")