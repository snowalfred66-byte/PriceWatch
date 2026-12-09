import sqlite3
import logging
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "database.db"

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    filename=LOG_DIR / "database.log")

def connect_db():
    try:
        connection = sqlite3.connect(DB_PATH)
        connection.execute("PRAGMA foreign_keys=ON")
        return connection

    except sqlite3.Error as error:
        logging.error("Error %s", error)
        return None

def create_tables(connection):
    connection.execute(""" CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    link TEXT UNIQUE
    ); """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY,
            product_id INTEGER NOT NULL,
            price REAL NOT NULL,
            checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

def check_tables(connection):
    cursor = connection.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    tables = cursor.fetchall()
    print(tables)

def add_product(connection, product):
    connection.execute(
        """
        INSERT OR IGNORE INTO products (name, link)
        VALUES (?, ?)
        """,
        (product['name'], product['link'])
    )

    cursor = connection.execute(
        "SELECT id FROM products WHERE link = ?",
        (product['link'],)
    )

    return cursor.fetchone()[0]

def add_price(connection,product_id, price):
    connection.execute("INSERT INTO price_history(product_id, price) VALUES(?, ?)", (product_id, price))

def get_price_history(connection, product_id):
    cursor = connection.execute("SELECT * FROM price_history WHERE product_id = ?", (product_id,))
    results = cursor.fetchall()
    return results

def get_latest_prices(connection, product_id):
    cursor = connection.execute(
        """
        SELECT price
        FROM price_history
        WHERE product_id = ?
        ORDER BY checked_at DESC
        LIMIT 2
        """,
        (product_id,)
    )

    results = cursor.fetchall()
    return results

def check_price_drop(connection, product_id):
    prices = get_latest_prices(connection, product_id)

    if len(prices) < 2:
        return False

    latest_price = prices[0][0]
    previous_price = prices[1][0]

    return latest_price < previous_price
