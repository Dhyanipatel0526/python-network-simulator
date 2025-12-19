from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS packets (
    pid INTEGER PRIMARY KEY,
    flow_id TEXT,
    src TEXT,
    dst TEXT,
    size_bytes INTEGER,
    created_ms REAL
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    t_ms REAL,
    pid INTEGER,
    event TEXT,
    node TEXT,
    detail TEXT
);
"""

class SimDB:
    def __init__(self, path: Path, enable: bool = True):
        self.path = path
        self.enable = enable
        self.conn: Optional[sqlite3.Connection] = None
        if enable:
            self.conn = sqlite3.connect(str(path))
            self.conn.executescript(SCHEMA)
            self.conn.commit()

    def close(self) -> None:
        if self.conn:
            self.conn.commit()
            self.conn.close()
            self.conn = None

    def log_packet(self, pid: int, flow_id: str, src: str, dst: str, size_bytes: int, created_ms: float) -> None:
        if not self.conn:
            return
        self.conn.execute(
            "INSERT OR IGNORE INTO packets(pid, flow_id, src, dst, size_bytes, created_ms) VALUES (?, ?, ?, ?, ?, ?)",
            (pid, flow_id, src, dst, size_bytes, created_ms)
        )

    def log_event(self, t_ms: float, pid: int, event: str, node: str, detail: str = "") -> None:
        if not self.conn:
            return
        self.conn.execute(
            "INSERT INTO events(t_ms, pid, event, node, detail) VALUES (?, ?, ?, ?, ?)",
            (t_ms, pid, event, node, detail)
        )

    def commit(self) -> None:
        if self.conn:
            self.conn.commit()
