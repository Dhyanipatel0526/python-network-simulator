#!/usr/bin/env python3
from __future__ import annotations
import argparse
import sqlite3

def main():
    ap = argparse.ArgumentParser(description="Analyze sim.db created by python-network-simulator")
    ap.add_argument("--db", type=str, default="sim.db", help="Path to sqlite db")
    args = ap.parse_args()

    conn = sqlite3.connect(args.db)
    cur = conn.cursor()

    total_packets = cur.execute("SELECT COUNT(*) FROM packets").fetchone()[0]
    delivered = cur.execute("SELECT COUNT(*) FROM events WHERE event='DELIVER'").fetchone()[0]
    drops = cur.execute("SELECT event, COUNT(*) FROM events WHERE event LIKE 'DROP_%' GROUP BY event").fetchall()

    print("=== DB Analysis ===")
    print(f"Packets generated: {total_packets}")
    print(f"Delivered: {delivered}")
    if drops:
        print("Drops:")
        for ev, c in drops:
            print(f"  {ev}: {c}")
    conn.close()

if __name__ == "__main__":
    main()
