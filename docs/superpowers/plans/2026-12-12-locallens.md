# LocalLens Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. In this
> project Claude shows and explains the code one step at a time, and Cade puts it
> in, runs it and tests it. Steps use checkbox (`- [ ]`) syntax.

**Goal:** A Chrome extension that shows which nearby shops have the product on the page.

**Architecture:** One FastAPI app with a SQLite file serves the search address, the
shop owner page and a practice product page. A Manifest V3 popup reads the page
title and calls the search address.

**Tech Stack:** Python 3.9, FastAPI, `sqlite3`, plain HTML and JavaScript.

**Spec:** `docs/superpowers/specs/2026-12-12-locallens-design.md`

## Global Constraints

- Python 3.9: no `str | None` type hints.
- No new packages. Tests are plain `assert`s run with `.venv/bin/python test_app.py`.
- `.gitignore` holds `.venv/`, `*.db`, `__pycache__/`.
- Server address: `http://127.0.0.1:8001`. Start it with
  `.venv/bin/python -m uvicorn main:app --reload --port 8001`.
- Distances are straight-line miles.

## Review Focus

1. Empty or punctuation-only item name: never matches any page.
2. `lat`, `lon` or `radius_miles` out of range: rejected with 422.
3. A shop's key used on another shop's item: 404, item unchanged.
4. Server not running: the popup says so.
5. Location refused: the popup uses the typed latitude and longitude.

---

### Task 1: Server, database and made-up shops

**Files:** `main.py`, `database.py`, `seed.py`, `.gitignore`

**Produces:** `database.connect() -> sqlite3.Connection` (rows readable by name),
`database.init_db() -> None`, `database.hash_key(key: str) -> str` (SHA-256 hex).
Tables `stores(id, name, address, lat, lon, key_hash)` and
`items(id, store_id, name, price_cents, quantity)`.

- [x] `GET /` returns `{"message": "LocalLens is running"}`; see it in the browser
- [x] `database.py`
- [x] `seed.py`: run as `.venv/bin/python seed.py LAT LON`; makes 3 made-up shops
      around that point with items, prints each shop's key once (`secrets.token_urlsafe`)
- [x] Commit

### Task 2: Matching and distance

**Files:** `matching.py`, `test_app.py`

**Produces:** `matches(item_name: str, title: str) -> bool`,
`miles_between(lat1, lon1, lat2, lon2) -> float`

- [x] Write the tests first and watch them fail:

```python
assert matches("Cordless Drill", "DeWalt 20V Cordless Drill Driver Kit")
assert not matches("Cordless Drill", "Cordless Phone")
assert matches("Hammer", "Claw Hammer 16 oz")
assert not matches("!!!", "Claw Hammer")
assert miles_between(36, -88, 36, -88) == 0
assert 68 < miles_between(36, -88, 37, -88) < 70
```

- [x] `matches`: lowercase words, scored against the shorter name; at least 60%
      of its words shared, and at least 2 (1 if it has one word); no words means False
- [x] `miles_between`: flat-map math (69 miles per degree, `math.cos` for
      longitude, `math.hypot`)
- [x] Tests pass; commit

### Task 3: Search address

**Files:** `main.py`, `test_app.py`

**Produces:** `GET /api/search?q=&lat=&lon=&radius_miles=` returning a list of
`{store, address, lat, lon, item, price_cents, quantity, distance_miles}`, nearest
first. `q` 1 to 300 characters; `lat` -90 to 90; `lon` -180 to 180;
`radius_miles` over 0, up to 100, default 10.

- [x] Test with `fastapi.testclient.TestClient`: a bad `lat` gives 422
- [x] Write the address; try it in the browser; commit

### Task 4: Owner page

**Files:** `main.py`, `owner/index.html`, `owner/script.js`, `owner/style.css`,
`test_app.py`

**Consumes:** `hash_key`. **Produces:** `GET/POST /api/inventory`,
`PUT/DELETE /api/inventory/{item_id}` with header `X-Store-Key`; body
`{name, price_cents >= 0, quantity >= 0}`; page at `/owner`.

- [x] Tests: missing or wrong key gives 401; another shop's item gives 404
- [x] Addresses, then the page (labels on every field, `textContent` for names)
- [x] Commit

### Task 5: Extension

**Files:** `practice/index.html`, `extension/manifest.json`,
`extension/popup.html`, `extension/popup.js`, `extension/popup.css`,
`main.py` (`/practice`)

**Consumes:** the search address.

- [x] Practice page with `<h1 id="productTitle">`
- [x] Manifest V3: permissions `activeTab`, `scripting`, `storage`, `geolocation`;
      host permission `http://127.0.0.1:8001/*`
- [x] Popup: read `#productTitle`, else "page not supported" plus a search box
- [x] Location with typed fallback; radius choice; both saved
- [x] Results (Google Maps link made from `lat` and `lon`), "no shops found", and "server not running" messages
- [x] Load unpacked at `chrome://extensions`; try practice and Amazon; commit

### Task 6: README and demo

**Files:** `README.md`

- [x] What it is, how to run it, known limits
- [x] Website pre-launch checklist on the owner page

Tasks 7 to 10 were added on 2026-12-13, after reading the full brief on codyza.
The spec's list of six requirements was incomplete: the brief has nine.

### Task 7: Show when stock was last updated

**Files:** `database.py`, `main.py`, `test_app.py`, `extension/popup.js`

- [x] Every item remembers when it was last added or changed
- [x] The popup shows that date for each shop
- [x] Test; commit

### Task 8: Caching, so the popup asks the server less often

**Files:** `main.py`, `extension/popup.js`, `test_app.py`

- [x] Opening the popup again within 5 minutes reuses the last answer
- [x] The Find shops button always asks the server again
- [x] Test; add both to the README; commit

### Task 9: Interviews

**Files:** `docs/interviews.md`

- [ ] Question sheet
- [ ] Two real conversations with local business owners, written up

### Task 10: Hand in by Friday 2026-12-18

- [x] GitHub repository (the form requires a link)
- [x] Codyza's pre-review: 8/10, "fully ready to submit"
- [x] Its search fix: only load shops in a square around the shopper, sized by the
      distance they picked (its sample used a fixed size, which hid shops past
      about 11 miles). Its test layout suggestion was skipped
- [x] Submitted 2026-12-13, without the interviews
- [ ] Optional: a live link (+150 XP)
