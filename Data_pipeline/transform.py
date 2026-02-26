import os
import sqlite3
import json

# database path (same as ingestion)
DB_PATH = "data/raw_data.db"

# checkpoint file to track last processed record
CHECKPOINT_FILE = "data/last_processed_id.txt"


# ----------------------------
# CHECKPOINT HANDLING
# ----------------------------
def get_last_processed_id():
    """Read last processed ID from checkpoint file."""
    if not os.path.exists(CHECKPOINT_FILE):
        return 0

    with open(CHECKPOINT_FILE, "r") as f:
        return int(f.read().strip())


def update_last_processed_id(last_id):
    """Update checkpoint file."""
    with open(CHECKPOINT_FILE, "w") as f:
        f.write(str(last_id))


# ----------------------------
# DATABASE SETUP
# ----------------------------
def init_silver_table(conn):
    """Create crypto_silver table if it does not exist."""
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crypto_silver (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_id INTEGER,
            symbol TEXT,
            price_usd REAL,
            market_cap REAL,
            volume_24h REAL,
            api_last_updated TEXT,
            ingestion_timestamp TEXT
        )
    """)

    # index for faster queries
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_crypto_silver_symbol
        ON crypto_silver(symbol)
    """)

    conn.commit()


# ----------------------------
# TRANSFORMATION LOGIC
# ----------------------------
def parse_crypto_data(raw_record):
    """
    Extract required fields from CoinMarketCap JSON.
    Returns list of flattened records (one per coin).
    """

    raw_id = raw_record["id"]
    ingestion_timestamp = raw_record["timestamp"]

    try:
        data_json = json.loads(raw_record["raw_json"])
        crypto_data = data_json.get("data", {})
    except Exception:
        return []

    flattened_records = []

    for symbol, coin_data in crypto_data.items():
        quote = coin_data.get("quote", {}).get("USD", {})

        record = (
            raw_id,
            symbol,
            quote.get("price"),
            quote.get("market_cap"),
            quote.get("volume_24h"),
            quote.get("last_updated"),
            ingestion_timestamp
        )

        flattened_records.append(record)

    return flattened_records


# ----------------------------
# MAIN TRANSFORM PROCESS
# ----------------------------
def transform_new_data():
    """Process only new records using checkpoint system."""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    init_silver_table(conn)

    last_processed_id = get_last_processed_id()
    print(f"Last processed ID: {last_processed_id}")

    # fetch only new records
    cursor.execute("""
        SELECT id, timestamp, raw_json
        FROM crypto_raw
        WHERE id > ?
        ORDER BY id ASC
    """, (last_processed_id,))

    rows = cursor.fetchall()

    if not rows:
        print("No new data to process.")
        conn.close()
        return

    max_id_processed = last_processed_id
    silver_records = []

    for row in rows:
        parsed = parse_crypto_data(row)
        silver_records.extend(parsed)
        max_id_processed = max(max_id_processed, row["id"])

    # insert transformed records
    if silver_records:
        cursor.executemany("""
            INSERT INTO crypto_silver (
                raw_id,
                symbol,
                price_usd,
                market_cap,
                volume_24h,
                api_last_updated,
                ingestion_timestamp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, silver_records)

        conn.commit()
        print(f"Inserted {len(silver_records)} transformed records.")

    # update checkpoint
    update_last_processed_id(max_id_processed)
    print(f"Updated checkpoint to ID: {max_id_processed}")

    conn.close()


if __name__ == "__main__":
    transform_new_data()
