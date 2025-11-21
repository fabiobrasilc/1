"""
Database module for stock dashboard.
Handles SQLite operations for storing stocks, prices, and news.
"""

import sqlite3
from datetime import datetime
from pathlib import Path

DATABASE_PATH = Path(__file__).parent.parent / "stocks.db"


def get_connection():
    """Get a database connection."""
    return sqlite3.connect(DATABASE_PATH)


def init_database():
    """Initialize the database with required tables."""
    conn = get_connection()
    cursor = conn.cursor()

    # Watchlist table - stocks user wants to track
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT UNIQUE NOT NULL,
            name TEXT,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Stock prices table - historical and current prices
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            price REAL,
            change_percent REAL,
            volume INTEGER,
            market_cap REAL,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (symbol) REFERENCES watchlist(symbol)
        )
    """)

    # News articles table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            url TEXT,
            source TEXT,
            published_at TIMESTAMP,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (symbol) REFERENCES watchlist(symbol)
        )
    """)

    conn.commit()
    conn.close()


# Watchlist operations
def add_stock(symbol: str, name: str = None):
    """Add a stock to the watchlist."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO watchlist (symbol, name) VALUES (?, ?)",
            (symbol.upper(), name)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Stock already exists
    finally:
        conn.close()


def remove_stock(symbol: str):
    """Remove a stock from the watchlist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM watchlist WHERE symbol = ?", (symbol.upper(),))
    cursor.execute("DELETE FROM stock_prices WHERE symbol = ?", (symbol.upper(),))
    cursor.execute("DELETE FROM news WHERE symbol = ?", (symbol.upper(),))
    conn.commit()
    conn.close()


def get_watchlist():
    """Get all stocks in the watchlist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT symbol, name, added_at FROM watchlist ORDER BY added_at DESC")
    stocks = cursor.fetchall()
    conn.close()
    return [{"symbol": s[0], "name": s[1], "added_at": s[2]} for s in stocks]


# Price operations
def save_stock_price(symbol: str, price: float, change_percent: float,
                     volume: int, market_cap: float):
    """Save current stock price data."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO stock_prices (symbol, price, change_percent, volume, market_cap)
        VALUES (?, ?, ?, ?, ?)
    """, (symbol.upper(), price, change_percent, volume, market_cap))
    conn.commit()
    conn.close()


def get_latest_price(symbol: str):
    """Get the most recent price for a stock."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT price, change_percent, volume, market_cap, fetched_at
        FROM stock_prices
        WHERE symbol = ?
        ORDER BY fetched_at DESC
        LIMIT 1
    """, (symbol.upper(),))
    result = cursor.fetchone()
    conn.close()

    if result:
        return {
            "price": result[0],
            "change_percent": result[1],
            "volume": result[2],
            "market_cap": result[3],
            "fetched_at": result[4]
        }
    return None


# News operations
def save_news(symbol: str, title: str, description: str, url: str,
              source: str, published_at: str):
    """Save a news article."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO news (symbol, title, description, url, source, published_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (symbol.upper(), title, description, url, source, published_at))
    conn.commit()
    conn.close()


def get_news(symbol: str, limit: int = 10):
    """Get recent news for a stock."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT title, description, url, source, published_at
        FROM news
        WHERE symbol = ?
        ORDER BY published_at DESC
        LIMIT ?
    """, (symbol.upper(), limit))
    results = cursor.fetchall()
    conn.close()

    return [{
        "title": r[0],
        "description": r[1],
        "url": r[2],
        "source": r[3],
        "published_at": r[4]
    } for r in results]


def clear_old_news(days: int = 7):
    """Remove news older than specified days."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM news
        WHERE fetched_at < datetime('now', ?)
    """, (f'-{days} days',))
    conn.commit()
    conn.close()


# Initialize database on module import
init_database()
