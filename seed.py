import secrets
import sys

import database

SHOPS = [
    ("Dave's Hardware", "101 Main St", 0.01, 0.00,[("Cordless Drill", 4999, 3),("Claw Hammer", 1299, 8)]),
    ("Smith Supply", "55 Oak Ave", 0.05, 0.02, [("Cordless Drill", 5499, 0), ("Tape Measure", 899, 12)]),
    ("River City Tools", "9 Depot Rd", -0.12, 0.08, [("Circular Saw", 7999, 2), ("Work Gloves", 649, 20)]),
]


def seed (lat, lon):
    database.init_db()
    conn = database.connect()
    if conn.execute("SELECT COUNT(*) FROM stores").fetchone()[0]:
        print("Shops are already there. Delete locallens.db to start over.")
        conn.close()
        return
    