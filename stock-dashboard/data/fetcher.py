"""
Fetcher module for retrieving stock and news data from APIs.
"""

import yfinance as yf
import requests
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.database import (
    get_watchlist,
    save_stock_price,
    save_news
)
from config import NEWS_API_KEY


def fetch_stock_data(symbol: str) -> dict:
    """
    Fetch current stock data using yfinance.

    Returns dict with price, change, volume, market_cap, name.
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        # Get current price and change
        current_price = info.get('currentPrice') or info.get('regularMarketPrice', 0)
        previous_close = info.get('previousClose', current_price)

        if previous_close and previous_close > 0:
            change_percent = ((current_price - previous_close) / previous_close) * 100
        else:
            change_percent = 0

        data = {
            'symbol': symbol.upper(),
            'name': info.get('shortName', symbol),
            'price': current_price,
            'change_percent': round(change_percent, 2),
            'volume': info.get('volume', 0),
            'market_cap': info.get('marketCap', 0),
            'high': info.get('dayHigh', 0),
            'low': info.get('dayLow', 0),
            'open': info.get('open', 0),
            'previous_close': previous_close
        }

        # Save to database
        save_stock_price(
            symbol=data['symbol'],
            price=data['price'],
            change_percent=data['change_percent'],
            volume=data['volume'],
            market_cap=data['market_cap']
        )

        return data

    except Exception as e:
        print(f"Error fetching stock data for {symbol}: {e}")
        return None


def fetch_stock_history(symbol: str, period: str = "1mo") -> list:
    """
    Fetch historical stock data for charting.

    Args:
        symbol: Stock ticker symbol
        period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max)

    Returns list of dicts with date, open, high, low, close, volume.
    """
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period)

        if hist.empty:
            return []

        # Convert to list of dicts
        history = []
        for date, row in hist.iterrows():
            history.append({
                'date': date.strftime('%Y-%m-%d'),
                'open': round(row['Open'], 2),
                'high': round(row['High'], 2),
                'low': round(row['Low'], 2),
                'close': round(row['Close'], 2),
                'volume': int(row['Volume'])
            })

        return history

    except Exception as e:
        print(f"Error fetching history for {symbol}: {e}")
        return []


def fetch_news(symbol: str, company_name: str = None) -> list:
    """
    Fetch news articles for a stock using NewsAPI.

    Args:
        symbol: Stock ticker symbol
        company_name: Company name for better search results

    Returns list of news articles.
    """
    if not NEWS_API_KEY:
        print("NewsAPI key not configured. Skipping news fetch.")
        return []

    try:
        # Use company name if available, otherwise use symbol
        query = company_name if company_name else symbol

        # Calculate date range (last 7 days)
        to_date = datetime.now()
        from_date = to_date - timedelta(days=7)

        url = "https://newsapi.org/v2/everything"
        params = {
            'q': query,
            'from': from_date.strftime('%Y-%m-%d'),
            'to': to_date.strftime('%Y-%m-%d'),
            'sortBy': 'publishedAt',
            'language': 'en',
            'pageSize': 10,
            'apiKey': NEWS_API_KEY
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        articles = []

        for article in data.get('articles', []):
            news_item = {
                'title': article.get('title', ''),
                'description': article.get('description', ''),
                'url': article.get('url', ''),
                'source': article.get('source', {}).get('name', 'Unknown'),
                'published_at': article.get('publishedAt', '')
            }
            articles.append(news_item)

            # Save to database
            save_news(
                symbol=symbol,
                title=news_item['title'],
                description=news_item['description'],
                url=news_item['url'],
                source=news_item['source'],
                published_at=news_item['published_at']
            )

        return articles

    except requests.RequestException as e:
        print(f"Error fetching news for {symbol}: {e}")
        return []


def refresh_all_data():
    """
    Refresh stock and news data for all stocks in watchlist.

    Returns dict with results for each stock.
    """
    watchlist = get_watchlist()
    results = {}

    for stock in watchlist:
        symbol = stock['symbol']

        # Fetch stock data
        stock_data = fetch_stock_data(symbol)

        # Fetch news using company name if available
        company_name = stock_data.get('name') if stock_data else None
        news = fetch_news(symbol, company_name)

        results[symbol] = {
            'stock_data': stock_data,
            'news_count': len(news)
        }

    return results
