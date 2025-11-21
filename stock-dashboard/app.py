"""
Stock News Dashboard - Main Streamlit Application
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

from data import (
    add_stock,
    remove_stock,
    get_watchlist,
    get_latest_price,
    get_news
)
from data.fetcher import (
    fetch_stock_data,
    fetch_stock_history,
    fetch_news,
    refresh_all_data
)
from config import APP_TITLE, CHART_PERIODS, NEWS_API_KEY

# Page configuration
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📈",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .stock-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
    }
    .positive { color: #00c853; }
    .negative { color: #ff1744; }
    .news-item {
        padding: 0.5rem 0;
        border-bottom: 1px solid #f0f0f0;
    }
    </style>
""", unsafe_allow_html=True)

# Title
st.title(f"📈 {APP_TITLE}")

# Sidebar - Watchlist Management
with st.sidebar:
    st.header("Watchlist Management")

    # Add stock form
    with st.form("add_stock_form"):
        new_symbol = st.text_input(
            "Add Stock Symbol",
            placeholder="e.g., AAPL",
            max_chars=10
        ).upper()
        submitted = st.form_submit_button("Add to Watchlist")

        if submitted and new_symbol:
            if add_stock(new_symbol):
                st.success(f"Added {new_symbol} to watchlist!")
                st.rerun()
            else:
                st.warning(f"{new_symbol} is already in your watchlist")

    st.divider()

    # Display current watchlist
    st.subheader("Your Stocks")
    watchlist = get_watchlist()

    if not watchlist:
        st.info("No stocks in watchlist. Add some above!")
    else:
        for stock in watchlist:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"**{stock['symbol']}**")
            with col2:
                if st.button("🗑️", key=f"del_{stock['symbol']}"):
                    remove_stock(stock['symbol'])
                    st.rerun()

    st.divider()

    # Refresh button
    if st.button("🔄 Refresh All Data", use_container_width=True):
        with st.spinner("Fetching latest data..."):
            results = refresh_all_data()
            st.success(f"Updated {len(results)} stocks!")
            st.rerun()

    # API Key warning
    if not NEWS_API_KEY:
        st.warning(
            "NewsAPI key not set. News features disabled. "
            "Set NEWS_API_KEY environment variable."
        )

# Main content area
if not watchlist:
    st.info(
        "👈 Add stocks to your watchlist using the sidebar to get started!\n\n"
        "**Examples:** AAPL, GOOGL, MSFT, AMZN, TSLA"
    )
else:
    # Stock selector
    selected_symbol = st.selectbox(
        "Select Stock to View",
        options=[s['symbol'] for s in watchlist],
        index=0
    )

    # Fetch current data
    with st.spinner(f"Loading {selected_symbol} data..."):
        stock_data = fetch_stock_data(selected_symbol)

    if stock_data:
        # Stock overview cards
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="Current Price",
                value=f"${stock_data['price']:.2f}",
                delta=f"{stock_data['change_percent']:.2f}%"
            )

        with col2:
            st.metric(
                label="Volume",
                value=f"{stock_data['volume']:,}" if stock_data['volume'] else "N/A"
            )

        with col3:
            market_cap = stock_data['market_cap']
            if market_cap:
                if market_cap >= 1e12:
                    cap_str = f"${market_cap/1e12:.2f}T"
                elif market_cap >= 1e9:
                    cap_str = f"${market_cap/1e9:.2f}B"
                else:
                    cap_str = f"${market_cap/1e6:.2f}M"
            else:
                cap_str = "N/A"
            st.metric(label="Market Cap", value=cap_str)

        with col4:
            st.metric(
                label="Day Range",
                value=f"${stock_data['low']:.2f} - ${stock_data['high']:.2f}"
            )

        # Two-column layout for chart and news
        chart_col, news_col = st.columns([2, 1])

        with chart_col:
            st.subheader(f"{stock_data['name']} ({selected_symbol})")

            # Period selector
            period = st.selectbox(
                "Chart Period",
                options=list(CHART_PERIODS.keys()),
                index=2  # Default to 1 Month
            )

            # Fetch history and create chart
            history = fetch_stock_history(selected_symbol, CHART_PERIODS[period])

            if history:
                df = pd.DataFrame(history)

                # Create candlestick chart
                fig = go.Figure(data=[go.Candlestick(
                    x=df['date'],
                    open=df['open'],
                    high=df['high'],
                    low=df['low'],
                    close=df['close'],
                    name=selected_symbol
                )])

                fig.update_layout(
                    title=f"{selected_symbol} Price Chart",
                    yaxis_title="Price ($)",
                    xaxis_title="Date",
                    height=400,
                    xaxis_rangeslider_visible=False
                )

                st.plotly_chart(fig, use_container_width=True)

                # Volume chart
                fig_volume = go.Figure(data=[go.Bar(
                    x=df['date'],
                    y=df['volume'],
                    name='Volume',
                    marker_color='lightblue'
                )])

                fig_volume.update_layout(
                    title="Trading Volume",
                    yaxis_title="Volume",
                    height=200
                )

                st.plotly_chart(fig_volume, use_container_width=True)
            else:
                st.warning("Unable to load chart data")

        with news_col:
            st.subheader("📰 Latest News")

            if NEWS_API_KEY:
                # Try to get news from database first
                news_articles = get_news(selected_symbol)

                # If no news in DB, fetch fresh
                if not news_articles:
                    news_articles = fetch_news(
                        selected_symbol,
                        stock_data.get('name')
                    )

                if news_articles:
                    for article in news_articles[:10]:
                        with st.container():
                            st.markdown(f"**[{article['title']}]({article['url']})**")
                            if article.get('description'):
                                st.caption(article['description'][:150] + "...")
                            st.caption(f"📰 {article['source']} | {article['published_at'][:10] if article['published_at'] else 'N/A'}")
                            st.divider()
                else:
                    st.info("No recent news found for this stock.")
            else:
                st.warning(
                    "Set up NewsAPI to see news articles.\n\n"
                    "1. Get free key at newsapi.org\n"
                    "2. Set NEWS_API_KEY environment variable"
                )

    else:
        st.error(f"Unable to fetch data for {selected_symbol}. Please check the symbol and try again.")

# Footer
st.divider()
st.caption(
    f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
    "Data from Yahoo Finance & NewsAPI"
)
