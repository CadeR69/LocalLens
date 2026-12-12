import secrets
import sys

import database

SHOPS = [
    ("Dave's Hardware", "101 Main St", 0.01, 0.00, [("Cordless Drill", 4999, 3), ("Claw Hammer", 1299, 8)]),
    ("Smith Supply", "55 Oak Ave", 0.05, 0.02, [("Cordless Drill", 5499, 0), ("Tape Measure", 899, 12)]),
    ("River City Tools", "9 Depot Rd", -0.12, 0.08, [("Circular Saw", 7999, 2), ("Work Gloves", 649, 20)]),
]


def seed(lat, lon):
    database.init_db()
    conn = database.connect()
    if conn.execute("SELECT COUNT(*) FROM stores").fetchone()[0]:
        print("Shops are already there. Delete locallens.db to start over.")
        conn.close()
        return

    for name, address, lat_off, lon_off, items in SHOPS:
        key = secrets.token_urlsafe(16)
        cursor = conn.execute(
            "INSERT INTO stores (name, address, lat, lon, key_hash) VALUES (?, ?, ?, ?, ?)",
            (name, address, lat + lat_off, lon + lon_off, database.hash_key(key)),
        )
        for item, price_cents, quantity in items:
            conn.execute(
                "INSERT INTO items (store_id, name, price_cents, quantity) VALUES (?, ?, ?, ?)",
                (cursor.lastrowid, item, price_cents, quantity),
            )
        print(name, "key:", key)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    seed(float(sys.argv[1]), float(sys.argv[2]))