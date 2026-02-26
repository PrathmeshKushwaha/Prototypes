import os
import time
import json
import sqlite3
from datetime import datetime

import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# load environment variables
load_dotenv()

API_KEY = os.getenv("CMC_API_KEY")

if not API_KEY:
    raise ValueError("CMC_API_KEY not found in environment variables.")

API_URL = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest"

PARAMS = {
    "symbol": "BTC,ETH,SOL",
    "convert": "USD"
}

HEADERS = {
    "Accept": "application/json",
    "X-CMC_PRO_API_KEY": API_KEY
}

DATA_DIR = "data"
DB_PATH = os.path.join(DATA_DIR, "raw_data.db")


def ensure_data_directory():
    """Ensure data/ directory exists."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def init_db():
    """Create SQLite database, enable WAL mode, and create schema."""
    ensure_data_directory()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Enable WAL mode for concurrent read/write
    cursor.execute("PRAGMA journal_mode=WAL;")

    # Create table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crypto_raw (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            raw_json TEXT
        )
    """)

    # Create index on timestamp for faster queries
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_crypto_raw_timestamp
        ON crypto_raw (timestamp)
    """)

    conn.commit()
    conn.close()


def create_session_with_retry():
    """Create requests session with automatic retry logic."""
    session = requests.Session()

    retry_strategy = Retry(
        total=5,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)

    session.headers.update(HEADERS)

    return session


def save_to_db(data):
    """Save raw JSON response to SQLite with timestamp."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    timestamp = datetime.utcnow().isoformat()
    raw_json = json.dumps(data)

    cursor.execute("""
        INSERT INTO crypto_raw (timestamp, raw_json)
        VALUES (?, ?)
    """, (timestamp, raw_json))

    conn.commit()
    conn.close()


def fetch_latest_quotes(session):
    """Fetch latest quotes for BTC, ETH, and SOL."""
    try:
        response = session.get(API_URL, params=PARAMS, timeout=10)

        if response.status_code == 200:
            try:
                return response.json()
            except json.JSONDecodeError:
                print("Invalid JSON response received.")
                return None
        else:
            print(f"API request failed: {response.status_code}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return None


def run_ingestion_loop():
    """Run continuous ingestion with 1-minute interval + usage tracking."""
    init_db()
    session = create_session_with_retry()

    print("Starting ingestion pipeline...")

    session_calls = 0
    MONTHLY_LIMIT = 10000  # free tier credit assumption

    while True:
        print("Fetching crypto data...")

        data = fetch_latest_quotes(session)

        if data:
            save_to_db(data)
            session_calls += 1

            monthly_percent = (session_calls / MONTHLY_LIMIT) * 100

            print(
                f"Data saved successfully. "
                f"[Session Usage: {session_calls} calls | "
                f"Monthly Est: {monthly_percent:.2f}% consumed]"
            )
        else:
            print("No data saved.")

        # sleep 60 seconds
        print("Sleeping for 60 seconds...\n")
        time.sleep(60)



if __name__ == "__main__":
    run_ingestion_loop()
