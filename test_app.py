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
    database.run("""
        INSERT INTO stores
        (name, address, lat, lon, key_hash)
        VALUES (?, '1 Test St', 36, -88, ?)
    """, [shop, database.hash_key(shop)])

url = "/api/inventory"
dave = {"X-Store-Key": "dave"}
wrong = {"X-Store-Key": "guess"}

assert client.get(url).status_code == 401
assert client.get(url, headers=wrong).status_code == 401
assert client.get(url, headers=dave).json() == []
print("all tests passed")
