"""Data module for stock dashboard."""

from .database import (
    init_database,
    add_stock,
    remove_stock,
    get_watchlist,
    save_stock_price,
    get_latest_price,
    save_news,
    get_news,
    clear_old_news
)

from .fetcher import (
    fetch_stock_data,
    fetch_stock_history,
    fetch_news,
    refresh_all_data
)

__all__ = [
    'init_database',
    'add_stock',
    'remove_stock',
    'get_watchlist',
    'save_stock_price',
    'get_latest_price',
    'save_news',
    'get_news',
    'clear_old_news',
    'fetch_stock_data',
    'fetch_stock_history',
    'fetch_news',
    'refresh_all_data'
]
