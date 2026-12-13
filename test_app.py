from fastapi.testclient import TestClient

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
print("all tests passed")
