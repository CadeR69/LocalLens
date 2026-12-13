# LocalLens

Shopping online? LocalLens shows which shops near you have the same thing.

It's a Chrome extension with a small server behind it. Click it on an Amazon
product page, and it lists nearby shops that carry that item, with the price,
how many are left, when that was last updated, how far away they are, and a map
link.

The shops in this demo are made up.

## What it does

| Job                                        | Where the code is               |
| ------------------------------------------ | ------------------------------- |
| Reads the product name from the page       | `extension/popup.js`            |
| Matches it against what the shops have     | `matching.py`                   |
| Lists nearby shops with price and stock    | `extension/popup.js`            |
| Filters by location and distance           | `main.py`, `matching.py`        |
| Shows when each item was last updated      | `main.py`, `extension/popup.js` |
| Reuses an answer for 5 minutes (caching)   | `main.py`, `extension/popup.js` |
| Lets shop owners add, change, remove items | `owner/`, `main.py`             |

## Run it

You need Python 3.9 or newer, and Chrome. On Windows, use
`.venv\Scripts\python` wherever you see `.venv/bin/python`.

1. In this folder, install what it needs:

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install fastapi uvicorn httpx
   ```

2. Make three pretend shops around a spot you pick (latitude, then longitude):

   ```bash
   .venv/bin/python seed.py 40.71 -74.01
   ```

   This prints a key for each shop, one time only. Save them: they open the
   owner page.

3. Start the server and leave it running:

   ```bash
   .venv/bin/python -m uvicorn main:app --port 8001
   ```

4. In Chrome, open `chrome://extensions`, turn on **Developer mode**, click
   **Load unpacked**, and pick the `extension` folder.

## Try it

1. Open <http://127.0.0.1:8001/practice>, a pretend product page, and click the
   LocalLens icon.
2. Type the latitude and longitude you picked, and press **Find shops**. It
   remembers them for next time.
3. Open a cordless drill on Amazon and click the icon again.
4. Open <http://127.0.0.1:8001/owner>, enter a shop's key, and change an item.
   Press **Find shops** again to see the new stock and the new time.

To run the checks: `.venv/bin/python test_app.py`

## Known limits

- It reads Amazon product pages. Anywhere else, you type the product.
- It matches names by the words they share. It can mix up sizes or models, and
  a page that says "Drill Driver" won't match a shop's "Cordless Drill".
- Opening the popup can show an answer up to 5 minutes old. **Find shops** always
  gets the latest.
- Distance is a straight line, not the drive.
- It runs on one computer. Real shops would need it on a public server.
- A lost shop key can't be recovered.

## Privacy

- It reads a page only when you click the icon.
- Your location is saved in Chrome on your computer and sent only to your own
  server. **Use my location** is optional, and Chrome may ask Google to find you.
- Shop keys are stored as hashes, so the database never holds the real ones.