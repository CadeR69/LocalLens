# LocalLens design

Status: approved by Cade (2026-12-12)

## Why

A bounty (800 XP, "weekend build", 7 days once claimed). Someone shopping online
should see which nearby local shops have the same product.

## What it must do (from the bounty)

1. A working Chrome extension
2. Read product names from supported shopping pages
3. Match them against a local inventory database
4. Show nearby businesses and availability
5. Let store owners manage their inventory
6. Filter by location and distance

Missed at first, added 2026-12-13 from the full brief:

7. Show when inventory was last updated
8. Cache results to make fewer API requests
9. Interview at least two local business owners and document their feedback

## Not building

Accounts and passwords, payments, links to real shops' sales systems, a map
inside the popup, Chrome Web Store publishing, shopping sites beyond Amazon.

A failure would be: the demo breaks because Amazon changed its page, or there is
code in it Cade cannot explain.

## Approaches

| | A: small and solid (picked) | B: bigger |
|---|---|---|
| Pages | Amazon + our own practice page | several real sites |
| Owners | one page, secret key per shop | accounts and logins |
| Maps | link to Google Maps | map in the popup |

Cade picked A: it covers all six requirements with less that can break in 7 days.

## How it works

```
product page -> extension popup -> GET /api/search -> FastAPI -> SQLite
                                                        ^
                                        owner page (shop's secret key)
```

### Server (FastAPI, Python 3.9, built-in `sqlite3`)

- `stores`: id, name, address, lat, lon, key_hash
- `items`: id, store_id, name, price_cents, quantity
- `GET /api/search?q=&lat=&lon=&radius_miles=` returns shop, address,
  location, item, price, quantity and distance in miles, nearest first. The
  popup turns the location into a Google Maps link.
- `GET/POST /api/inventory`, `PUT/DELETE /api/inventory/{id}`: the shop's key
  goes in an `X-Store-Key` header. A shop can only touch its own items.
- `/owner` (inventory page) and `/practice` (fake product page).
- A seed script makes a few made-up shops and prints their keys once.

### Matching

Lowercase both names, drop punctuation, split into words, and score against the
shorter of the two names. They match when they share at least 60% of its words,
and at least 2 (1 if it has only one word). So a search for just "drill" finds
"Cordless Drill". Known limit: it can mix up sizes or models.

### Distance

Straight-line miles with flat-map math, no maps service: a degree of latitude is
69 miles, and a degree of longitude shrinks by the cosine of the latitude.
Checked against the exact haversine formula for the lower 48 states: off by at
most 0.02 miles within 10 miles, and under 1% within 100. Changed from haversine
on 2026-12-12 so every line is one Cade can explain.

### Extension (Manifest V3, plain JavaScript)

- Runs only when clicked (`activeTab`, `scripting`).
- Reads `#productTitle` on Amazon and on the practice page. Otherwise it says
  the page is not supported and offers a search box.
- Location: the browser's, with a typed latitude and longitude as a fallback.
  Saved with the chosen radius in `chrome.storage.local`.
- Shows results with `textContent`, so a shop's typed text cannot run as code.
- Talks only to `http://127.0.0.1:8001`, sending the product name and location.

## Constraints

- No `str | None` style type hints (Python 3.9).
- The database file, keys and `.venv` stay out of Git.
- Claude shows and explains the code one step at a time; Cade puts it in, runs
  it and tests it.

## Checks

- `test_app.py`: matching, distance, and a wrong key being rejected.
- By hand: click the extension on the practice page and one Amazon page.
- Before submitting: the website pre-launch checklist for the owner page.

## Build order

1. Server starts, database and made-up shops
2. Matching and distance, with tests
3. Search address
4. Owner page
5. Extension
6. README and demo

## Checked against the brief (2026-12-13)

- The demo runs on Cade's laptop. A public web address is optional (+150 XP).
- The brief says nothing either way about made-up shops or AI guidance.
