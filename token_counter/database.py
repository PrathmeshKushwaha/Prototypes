import sqlite3
from datetime import datetime


DB_NAME = "slm_usage.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usage_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            model_id TEXT,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            total_tokens INTEGER
        )
    """)

    conn.commit()
    conn.close()


def log_transaction(model_id, prompt_tokens, completion_tokens, total_tokens):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO usage_logs (
            timestamp,
            model_id,
            prompt_tokens,
            completion_tokens,
            total_tokens
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        datetime.utcnow().isoformat(),
        model_id,
        prompt_tokens,
        completion_tokens,
        total_tokens
    ))

    conn.commit()
    conn.close()