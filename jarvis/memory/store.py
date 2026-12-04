import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "jarvis.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS music (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                mood TEXT NOT NULL DEFAULT 'tranquilo',
                favorite INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            )
        """)

def save_message(role: str, content: str):
    with connect() as db:
        db.execute(
            "INSERT INTO messages (role, content, created_at) VALUES (?, ?, ?)",
            (role, content, datetime.now(timezone.utc).isoformat())
        )

def history(limit: int = 30):
    with connect() as db:
        rows = db.execute(
            "SELECT role, content, created_at FROM messages ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [dict(row) for row in reversed(rows)]

def remember(content: str):
    with connect() as db:
        db.execute(
            "INSERT OR IGNORE INTO memories (content, created_at) VALUES (?, ?)",
            (content, datetime.now(timezone.utc).isoformat())
        )

def recall(limit: int = 20):
    with connect() as db:
        rows = db.execute(
            "SELECT content FROM memories ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [row["content"] for row in rows]

 
def add_music(filename: str, title: str, mood: str = "tranquilo", favorite: bool = False):
    with connect() as db:
        db.execute(
            "INSERT OR REPLACE INTO music (filename, title, mood, favorite, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (filename, title, mood, int(favorite), datetime.now(timezone.utc).isoformat())
        )

def list_music():
    with connect() as db:
        rows = db.execute(
            "SELECT filename, title, mood, favorite FROM music ORDER BY title COLLATE NOCASE"
        ).fetchall()
    return [dict(row) for row in rows]

def set_music_favorite(filename: str, favorite: bool):
    with connect() as db:
        db.execute("UPDATE music SET favorite = ? WHERE filename = ?", (int(favorite), filename))
