
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

st.set_page_config(page_title="FIN 330 Stock Analysis", layout="wide")

st.title("FIN 330 Stock Analysis Dashboard")

ticker = st.text_input("Enter Stock Ticker", "NVDA")

# Download data
data = yf.download(ticker, period="6mo")

if not data.empty:

    close = data["Close"].squeeze()

    # Current price and moving averages
    current_price = close.iloc[-1]

    ma20 = close.rolling(20).mean().iloc[-1]

    ma50 = close.rolling(50).mean().iloc[-1]

    # Trend Analysis
    if current_price > ma20 > ma50:
        trend = "Strong Uptrend"
    elif current_price < ma20 < ma50:
        trend = "Strong Downtrend"
    else:
        trend = "Mixed Trend"

    # RSI
    delta = close.diff()

    gain = delta.clip(lower=0)

    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(14).mean()

    avg_loss = loss.rolling(14).mean()

    rs = avg_gain / avg_loss

    rsi = 100 - (100 / (1 + rs))

    current_rsi = rsi.iloc[-1]

    if current_rsi > 70:
        rsi_status = "Overbought"
    elif current_rsi < 30:
        rsi_status = "Oversold"
    else:
        rsi_status = "Neutral"

    # Volatility
    daily_returns = close.pct_change().dropna()

    volatility = (
        daily_returns.rolling(20).std().iloc[-1]
        * np.sqrt(252)
    )

    if volatility > 0.40:
        volatility_level = "High"
    elif volatility > 0.25:
        volatility_level = "Medium"
    else:
        volatility_level = "Low"

    # Recommendation
    if trend == "Strong Uptrend" and rsi_status != "Overbought":
        recommendation = "Buy"
    elif trend == "Strong Downtrend" and rsi_status != "Oversold":
        recommendation = "Sell"
    else:
        recommendation = "Hold"

    # Display metrics
    st.header("Stock Analysis Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Current Price", f"${current_price:.2f}")

    with col2:
        st.metric("20-Day MA", f"${ma20:.2f}")

    with col3:
        st.metric("50-Day MA", f"${ma50:.2f}")

    col4, col5 = st.columns(2)

    with col4:
        st.metric("RSI", f"{current_rsi:.2f}")

    with col5:
        st.metric("Annualized Volatility", f"{volatility:.2%}")

    st.subheader("Price and Moving Average Chart")

    chart_data = pd.DataFrame({
        "Close": close,
        "20-Day MA": close.rolling(20).mean(),
        "50-Day MA": close.rolling(50).mean()
    })

    st.line_chart(chart_data)

    st.subheader("Analysis")

    st.write(f"**Trend:** {trend}")
    st.write(f"**RSI Status:** {rsi_status}")
    st.write(f"**Volatility Classification:** {volatility_level}")
    st.write(f"**Recommendation:** {recommendation}")

    st.subheader("Interpretation")

    st.write(
        f"{ticker} is currently in a {trend.lower()}. "
        f"The RSI is {current_rsi:.2f}, indicating the stock is "
        f"{rsi_status.lower()}. "
        f"The annualized volatility is {volatility:.2%}, which is considered "
        f"{volatility_level.lower()} volatility. "
        f"Based on these indicators, the recommendation is {recommendation}."
    )

else:
    st.error("Unable to download stock data. Please check the ticker symbol.")
st.header("Portfolio Performance Dashboard")
# Portfolio Setup

stocks = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL"]

weights = np.array([0.20, 0.20, 0.20, 0.20, 0.20])

benchmark = "SPY"

# Download Data

portfolio_data = yf.download(
    stocks + [benchmark],
    period="1y"
)["Close"]

# Daily Returns

returns = portfolio_data.pct_change().dropna()

portfolio_returns = (
    returns[stocks] * weights
).sum(axis=1)

benchmark_returns = returns[benchmark]

# Performance Metrics

portfolio_total_return = (
    (1 + portfolio_returns).prod() - 1
)

benchmark_total_return = (
    (1 + benchmark_returns).prod() - 1
)

relative_performance = (
    portfolio_total_return
    - benchmark_total_return
)

portfolio_volatility = (
    portfolio_returns.std()
    * np.sqrt(252)
)

sharpe_ratio = (
    portfolio_returns.mean() * 252
) / portfolio_volatility

# Display Results

st.subheader("Portfolio Results")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Portfolio Return",
        f"{portfolio_total_return:.2%}"
    )

with col2:
    st.metric(
        "Benchmark Return",
        f"{benchmark_total_return:.2%}"
    )

with col3:
    st.metric(
        "Outperformance",
        f"{relative_performance:.2%}"
    )

col4, col5 = st.columns(2)

with col4:
    st.metric(
        "Portfolio Volatility",
        f"{portfolio_volatility:.2%}"
    )

with col5:
    st.metric(
        "Sharpe Ratio",
        f"{sharpe_ratio:.2f}"
    )
# Portfolio vs Benchmark Chart

comparison = pd.DataFrame({
    "Portfolio": (1 + portfolio_returns).cumprod(),
    "SPY": (1 + benchmark_returns).cumprod()
})

st.subheader("Portfolio vs Benchmark Performance")

st.line_chart(comparison)
st.subheader("Portfolio Interpretation")

if relative_performance > 0:
    performance_text = "outperformed"
else:
    performance_text = "underperformed"

st.write(
    f"The portfolio returned {portfolio_total_return:.2%} over the past year, "
    f"while the SPY benchmark returned {benchmark_total_return:.2%}. "
    f"This means the portfolio {performance_text} the benchmark by "
    f"{abs(relative_performance):.2%}. "
    f"The portfolio's annualized volatility was "
    f"{portfolio_volatility:.2%}, and its Sharpe Ratio was "
    f"{sharpe_ratio:.2f}."
)
st.subheader("Portfolio Holdings")

holdings = pd.DataFrame({
    "Stock": stocks,
    "Weight": weights
})

st.dataframe(holdings)
st.write(f"Benchmark ETF: {benchmark}")
st.write(f"Total Portfolio Weight: {weights.sum():.2f}")
st.subheader("Daily Returns for Portfolio Stocks")

st.dataframe(returns[stocks].tail())
st.write(f"Benchmark ETF: {benchmark}")
st.write(f"Total Portfolio Weight: {weights.sum():.2f}")


