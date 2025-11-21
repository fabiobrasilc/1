# Stock News Dashboard

A Python dashboard for tracking stocks and company news using Streamlit.

## Features

- Track multiple stocks in a personal watchlist
- View current prices, volume, and market cap
- Interactive candlestick charts with multiple time periods
- Company news aggregation via NewsAPI
- SQLite database for data persistence

## Setup

1. Install dependencies:
   ```bash
   cd stock-dashboard
   pip install -r requirements.txt
   ```

2. (Optional) Set up NewsAPI for news features:
   - Get a free API key at https://newsapi.org/register
   - Set environment variable:
     ```bash
     export NEWS_API_KEY=your_api_key_here
     ```

3. Run the dashboard:
   ```bash
   streamlit run app.py
   ```

4. Open browser at http://localhost:8501

## Usage

1. Add stock symbols to your watchlist using the sidebar
2. Click "Refresh All Data" to fetch latest prices and news
3. Select a stock to view detailed charts and news
4. Remove stocks by clicking the trash icon

## Project Structure

```
stock-dashboard/
├── app.py              # Main Streamlit application
├── config.py           # Configuration settings
├── requirements.txt    # Python dependencies
├── stocks.db           # SQLite database (created on first run)
└── data/
    ├── __init__.py
    ├── database.py     # Database operations
    └── fetcher.py      # API fetching logic
```

## Notes

- Stock data is fetched from Yahoo Finance (no API key required)
- News requires a NewsAPI key (free tier: 100 requests/day)
- Data is cached in SQLite to reduce API calls
