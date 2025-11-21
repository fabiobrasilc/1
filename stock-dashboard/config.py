"""
Configuration settings for the stock dashboard.
"""

import os

# NewsAPI Configuration
# Get your free API key at: https://newsapi.org/register
NEWS_API_KEY = os.environ.get('NEWS_API_KEY', '')

# Application Settings
APP_TITLE = "Stock News Dashboard"
DEFAULT_STOCKS = ['AAPL', 'GOOGL', 'MSFT']  # Default stocks to add on first run

# Chart Settings
CHART_PERIODS = {
    '1 Day': '1d',
    '5 Days': '5d',
    '1 Month': '1mo',
    '3 Months': '3mo',
    '6 Months': '6mo',
    '1 Year': '1y',
}

# News Settings
MAX_NEWS_ARTICLES = 10
NEWS_RETENTION_DAYS = 7

# Refresh interval in minutes (for future auto-refresh feature)
REFRESH_INTERVAL = 15
