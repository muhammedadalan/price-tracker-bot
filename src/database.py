import sqlite3
from datetime import datetime, timezone

DB_PATH = "prices.db"

def init_db() -> None:
    """Fiyat geçmişi tablosunu oluşturur."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                url TEXT NOT NULL,
                price REAL NOT NULL,
                checked_at TEXT NOT NULL
            )
            """
        )

def save_price(product_name: str, url: str, price: float) -> None:
    """Çekilen fiyatı zaman damgasıyla veritabanına kaydeder."""
    timestamp = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO price_history (product_name, url, price, checked_at) VALUES (?, ?, ?, ?)",
            (product_name, url, price, timestamp),
        )