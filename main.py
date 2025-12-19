#!/usr/bin/env python3
from __future__ import annotations
import argparse
from pathlib import Path
import json
from netsim.sim import Simulator

def main():
    ap = argparse.ArgumentParser(description="Python Network Simulator v2 (routing + failures + dashboard)")
    ap.add_argument("--config", "-c", type=str, default="configs/failure_demo.json", help="Path to JSON config")
    ap.add_argument("--routing", choices=["dijkstra", "dv"], default="dijkstra", help="Routing algorithm")
    ap.add_argument("--until-ms", type=float, default=None, help="Override simulation end time (ms)")
    ap.add_argument("--seed", type=int, default=7, help="Random seed")
    ap.add_argument("--db", type=str, default="sim.db", help="SQLite DB file for logs")
    ap.add_argument("--no-db", action="store_true", help="Disable SQLite logging")
    args = ap.parse_args()

    cfg_path = Path(args.config)
    sim = Simulator.from_config(cfg_path, seed=args.seed, db_path=Path(args.db), enable_db=(not args.no_db), routing=args.routing)
    sim.start()

    until_ms = args.until_ms
    if until_ms is None:
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        flows = cfg.get("flows", [])
        until_ms = max([float(f.get("stop_ms", 10_000)) for f in flows] + [10_000.0])

    sim.run(until_ms=float(until_ms))
    print(sim.pretty_summary())
    print(f"DB log: {args.db}" if not args.no_db else "DB logging disabled.")

if __name__ == "__main__":
    main()
