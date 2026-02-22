import sqlite3
from pathlib import Path
from typing import Dict, Any, Optional

DB_PATH = Path(__file__).parent / "tradescout.db"


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE,
            title TEXT,
            score INTEGER,
            flags TEXT,
            sentiment INTEGER,
            query TEXT,
            first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()


def upsert_opportunity(data: Dict[str, Any]):
    with get_conn() as conn:
        c = conn.cursor()

        c.execute("""
        INSERT INTO opportunities (url, title, score, flags, sentiment, query)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(url) DO UPDATE SET
            score=excluded.score,
            flags=excluded.flags,
            sentiment=excluded.sentiment,
            query=excluded.query,
            last_seen=CURRENT_TIMESTAMP
        """, (
            data.get("url"),
            data.get("title"),
            data.get("score"),
            ",".join(data.get("flags", [])),
            data.get("sentiment_hint"),
            data.get("query"),
        ))

        conn.commit()
