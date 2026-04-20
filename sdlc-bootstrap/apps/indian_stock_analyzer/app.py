"""
Indian Stock Market Analyzer
Analyzes NSE-listed stocks using technical and fundamental indicators
to suggest the top 10 investment opportunities.
"""

import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from io import StringIO
from urllib.parse import quote
from urllib.request import Request, urlopen
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

warnings.filterwarnings("ignore")

NIFTY_500_WIKI_URL = "https://en.wikipedia.org/wiki/NIFTY_500"
NSE_INDEX_API_URL = "https://www.nseindia.com/api/equity-stockIndices?index={index_name}"
LOCAL_NIFTY500_SNAPSHOT = Path(__file__).with_name("nifty500_snapshot.csv")

# ---------------------------------------------------------------------------
# Stock universe - Nifty 50 + selected Nifty Next 50 (NSE tickers)
# ---------------------------------------------------------------------------
STOCK_UNIVERSE: dict[str, str] = {
    # IT
    "TCS.NS": "TCS",
    "INFY.NS": "Infosys",
    "WIPRO.NS": "Wipro",
    "HCLTECH.NS": "HCL Technologies",
    "TECHM.NS": "Tech Mahindra",
    "LTIM.NS": "LTIMindtree",
    # Banking & Finance
    "HDFCBANK.NS": "HDFC Bank",
    "ICICIBANK.NS": "ICICI Bank",
    "KOTAKBANK.NS": "Kotak Mahindra Bank",
    "SBIN.NS": "State Bank of India",
    "AXISBANK.NS": "Axis Bank",
    "BAJFINANCE.NS": "Bajaj Finance",
    "BAJAJFINSV.NS": "Bajaj Finserv",
    "INDUSINDBK.NS": "IndusInd Bank",
    "HDFCLIFE.NS": "HDFC Life Insurance",
    "SBILIFE.NS": "SBI Life Insurance",
    # Automobile
    "MARUTI.NS": "Maruti Suzuki",
    "TATAMOTORS.NS": "Tata Motors",
    "M&M.NS": "Mahindra & Mahindra",
    "BAJAJ-AUTO.NS": "Bajaj Auto",
    "EICHERMOT.NS": "Eicher Motors",
    "HEROMOTOCO.NS": "Hero MotoCorp",
    # Consumer Goods / FMCG
    "HINDUNILVR.NS": "Hindustan Unilever",
    "ITC.NS": "ITC",
    "NESTLEIND.NS": "Nestle India",
    "BRITANNIA.NS": "Britannia Industries",
    "DABUR.NS": "Dabur India",
    "MARICO.NS": "Marico",
    # Pharma & Healthcare
    "SUNPHARMA.NS": "Sun Pharmaceutical",
    "DRREDDY.NS": "Dr Reddy's Laboratories",
    "CIPLA.NS": "Cipla",
    "DIVISLAB.NS": "Divi's Laboratories",
    "APOLLOHOSP.NS": "Apollo Hospitals",
    # Energy & Power
    "RELIANCE.NS": "Reliance Industries",
    "ONGC.NS": "Oil & Natural Gas Corp",
    "NTPC.NS": "NTPC",
    "POWERGRID.NS": "Power Grid Corp",
    "BPCL.NS": "Bharat Petroleum",
    "IOC.NS": "Indian Oil Corp",
    # Metals & Mining
    "TATASTEEL.NS": "Tata Steel",
    "HINDALCO.NS": "Hindalco Industries",
    "JSWSTEEL.NS": "JSW Steel",
    "COALINDIA.NS": "Coal India",
    "VEDL.NS": "Vedanta",
    # Cement & Construction
    "ULTRACEMCO.NS": "UltraTech Cement",
    "SHREECEM.NS": "Shree Cement",
    "GRASIM.NS": "Grasim Industries",
    "LT.NS": "Larsen & Toubro",
    # Telecom
    "BHARTIARTL.NS": "Bharti Airtel",
    # Consumer Discretionary
    "ASIANPAINT.NS": "Asian Paints",
    "TITAN.NS": "Titan Company",
    "DMART.NS": "Avenue Supermarts (DMart)",
    "TRENT.NS": "Trent",
    # Conglomerates
    "ADANIENT.NS": "Adani Enterprises",
    "ADANIPORTS.NS": "Adani Ports & SEZ",
}

SECTOR_MAP: dict[str, list[str]] = {
    "All Sectors": list(STOCK_UNIVERSE.keys()),
    "IT": ["TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS", "TECHM.NS", "LTIM.NS"],
    "Banking & Finance": ["HDFCBANK.NS", "ICICIBANK.NS", "KOTAKBANK.NS", "SBIN.NS",
                          "AXISBANK.NS", "BAJFINANCE.NS", "BAJAJFINSV.NS", "INDUSINDBK.NS",
                          "HDFCLIFE.NS", "SBILIFE.NS"],
    "Automobile": ["MARUTI.NS", "TATAMOTORS.NS", "M&M.NS", "BAJAJ-AUTO.NS",
                   "EICHERMOT.NS", "HEROMOTOCO.NS"],
    "FMCG": ["HINDUNILVR.NS", "ITC.NS", "NESTLEIND.NS", "BRITANNIA.NS", "DABUR.NS", "MARICO.NS"],
    "Pharma": ["SUNPHARMA.NS", "DRREDDY.NS", "CIPLA.NS", "DIVISLAB.NS", "APOLLOHOSP.NS"],
    "Energy": ["RELIANCE.NS", "ONGC.NS", "NTPC.NS", "POWERGRID.NS", "BPCL.NS", "IOC.NS"],
    "Metals": ["TATASTEEL.NS", "HINDALCO.NS", "JSWSTEEL.NS", "COALINDIA.NS", "VEDL.NS"],
    "Cement & Construction": ["ULTRACEMCO.NS", "SHREECEM.NS", "GRASIM.NS", "LT.NS"],
}


def normalize_nse_symbol(symbol: str) -> str:
    """Normalize raw symbol text to a yfinance NSE ticker symbol."""
    value = str(symbol).strip().upper().replace(" ", "")
    if not value:
        return ""

    # Preserve legitimate NSE suffix, normalize only the base symbol.
    if value.endswith(".NS"):
        base = value[:-3]
    elif value.endswith("-NS"):
        base = value[:-3]
    else:
        base = value

    base = base.replace(".", "-")
    return f"{base}.NS"


@st.cache_data(ttl=86400, show_spinner=False)
def fetch_nifty500_universe() -> dict[str, str]:
    """Fetch NIFTY 500 constituents using NSE API, then Wikipedia fallback."""

    browser_headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json,text/html,text/plain,*/*",
        "Referer": "https://www.nseindia.com/",
        "Origin": "https://www.nseindia.com",
    }

    # Primary source: NSE index API (more stable than HTML scraping).
    try:
        index_name = quote("NIFTY 500")
        api_url = NSE_INDEX_API_URL.format(index_name=index_name)

        # Prime session cookies.
        _ = urlopen(Request("https://www.nseindia.com", headers=browser_headers), timeout=15).read()
        raw = urlopen(Request(api_url, headers=browser_headers), timeout=20).read().decode("utf-8", errors="ignore")
        payload = json.loads(raw)
        records = payload.get("data", []) if isinstance(payload, dict) else []
        ticker_map: dict[str, str] = {}
        for row in records:
            symbol = normalize_nse_symbol(row.get("symbol", ""))
            if not symbol:
                continue
            company = str(row.get("companyName", row.get("symbol", symbol))).strip()
            ticker_map[symbol] = company
        if len(ticker_map) >= 300:
            return ticker_map
    except Exception:
        pass

    # Secondary source: Wikipedia table parsing.
    try:
        wiki_html = urlopen(Request(NIFTY_500_WIKI_URL, headers=browser_headers), timeout=20).read().decode("utf-8", errors="ignore")
        tables = pd.read_html(StringIO(wiki_html))
    except Exception:
        return {}

    ticker_map: dict[str, str] = {}
    for table in tables:
        cols = [str(c).strip().lower() for c in table.columns]
        symbol_col = None
        name_col = None
        for c in table.columns:
            c_lower = str(c).strip().lower()
            if symbol_col is None and "symbol" in c_lower:
                symbol_col = c
            if name_col is None and ("company" in c_lower or "name" == c_lower):
                name_col = c

        if symbol_col is None:
            continue

        for _, row in table.iterrows():
            symbol = normalize_nse_symbol(row.get(symbol_col, ""))
            if not symbol:
                continue
            company = str(row.get(name_col, symbol.replace(".NS", ""))).strip() if name_col else symbol.replace(".NS", "")
            ticker_map[symbol] = company

    # Guardrail: only accept if a reasonable number of constituents were detected.
    if len(ticker_map) < 300:
        return {}
    return ticker_map


@st.cache_data(ttl=86400, show_spinner=False)
def load_local_nifty500_snapshot() -> dict[str, str]:
    """Load bundled NIFTY 500 ticker snapshot from local CSV."""
    if not LOCAL_NIFTY500_SNAPSHOT.exists():
        return {}
    try:
        df = pd.read_csv(LOCAL_NIFTY500_SNAPSHOT)
        if "ticker" not in df.columns:
            return {}
        name_col = "company" if "company" in df.columns else "ticker"
        out: dict[str, str] = {}
        for _, row in df.iterrows():
            t = normalize_nse_symbol(row.get("ticker", ""))
            if not t:
                continue
            out[t] = str(row.get(name_col, t.replace(".NS", ""))).strip()
        return out if len(out) >= 300 else {}
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Data fetching helpers
# ---------------------------------------------------------------------------

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_price_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Download OHLCV history for a single NSE ticker."""
    try:
        # Use Ticker.history() — always returns flat columns (no MultiIndex issues)
        raw = yf.Ticker(ticker).history(period=period, interval="1d", auto_adjust=True)
        if raw.empty:
            return pd.DataFrame()
        # Normalize column names (strip whitespace, title-case)
        raw.columns = [str(c).strip().title() for c in raw.columns]
        needed = {"Open", "High", "Low", "Close", "Volume"}
        if not needed.issubset(set(raw.columns)):
            return pd.DataFrame()
        df = raw[list(needed)].copy()
        df.index = pd.to_datetime(df.index)
        df = df.dropna()
        for col in needed:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df.dropna()
        # Sanity-check: reject rows where Close is clearly nonsensical (<= 0)
        df = df[df["Close"] > 0]
        return df
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_fundamentals(ticker: str) -> dict:
    """Return key fundamental metrics from yfinance info."""
    defaults: dict = {
        "pe_ratio": None,
        "pb_ratio": None,
        "dividend_yield": 0.0,
        "market_cap": None,
        "revenue_growth": None,
        "profit_margins": None,
        "eps_trailing": None,
        "debt_to_equity": None,
        "roe": None,
        "current_ratio": None,
        "sector": "Unknown",
        "industry": "Unknown",
        "name": ticker,
    }
    try:
        info = yf.Ticker(ticker).info
        defaults.update({
            "pe_ratio": info.get("trailingPE") or info.get("forwardPE"),
            "pb_ratio": info.get("priceToBook"),
            "dividend_yield": (info.get("dividendYield") or 0.0) * 100,
            "market_cap": info.get("marketCap"),
            "revenue_growth": (info.get("revenueGrowth") or 0.0) * 100,
            "profit_margins": (info.get("profitMargins") or 0.0) * 100,
            "eps_trailing": info.get("trailingEps"),
            "debt_to_equity": info.get("debtToEquity"),
            "roe": (info.get("returnOnEquity") or 0.0) * 100,
            "current_ratio": info.get("currentRatio"),
            "sector": info.get("sector", "Unknown"),
            "industry": info.get("industry", "Unknown"),
            "name": info.get("longName") or info.get("shortName") or ticker,
        })
    except Exception:
        pass
    return defaults


# ---------------------------------------------------------------------------
# Technical indicator calculations (pure numpy/pandas, no ta library needed)
# ---------------------------------------------------------------------------

def compute_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=window - 1, min_periods=window).mean()
    avg_loss = loss.ewm(com=window - 1, min_periods=window).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def compute_macd(series: pd.Series,
                 fast: int = 12, slow: int = 26, signal: int = 9) -> tuple:
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def compute_bollinger(series: pd.Series, window: int = 20, std_mult: float = 2.0) -> tuple:
    mid = series.rolling(window=window).mean()
    std = series.rolling(window=window).std()
    upper = mid + std_mult * std
    lower = mid - std_mult * std
    return upper, mid, lower


def compute_indicators(df: pd.DataFrame) -> dict:
    """Compute all technical indicators and return latest values."""

    def _s(val, default: float = 0.0) -> float:
        """Safely extract a scalar from a Series/DataFrame cell."""
        if val is None:
            return default
        if isinstance(val, (pd.Series, pd.DataFrame)):
            val = val.iloc[0] if len(val) > 0 else default
        try:
            return float(val)
        except (TypeError, ValueError):
            return default

    close = df["Close"].squeeze()   # ensure 1-D Series
    volume = df["Volume"].squeeze()

    rsi = compute_rsi(close)
    macd_line, signal_line, macd_hist = compute_macd(close)
    bb_upper, bb_mid, bb_lower = compute_bollinger(close)

    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    ma200 = close.rolling(200).mean()

    avg_vol_20 = volume.rolling(20).mean()

    latest_close = _s(close.iloc[-1])
    latest_rsi = _s(rsi.iloc[-1]) if not rsi.isna().all() else 50.0
    latest_macd = _s(macd_line.iloc[-1]) if not macd_line.isna().all() else 0.0
    latest_signal = _s(signal_line.iloc[-1]) if not signal_line.isna().all() else 0.0
    latest_hist = _s(macd_hist.iloc[-1]) if not macd_hist.isna().all() else 0.0
    latest_bb_upper = _s(bb_upper.iloc[-1]) if not bb_upper.isna().all() else latest_close
    latest_bb_lower = _s(bb_lower.iloc[-1]) if not bb_lower.isna().all() else latest_close
    latest_ma20 = _s(ma20.iloc[-1]) if not ma20.isna().all() else latest_close
    latest_ma50 = _s(ma50.iloc[-1]) if not ma50.isna().all() else latest_close
    latest_ma200 = _s(ma200.iloc[-1]) if not ma200.isna().all() else latest_close
    latest_vol = _s(volume.iloc[-1])
    latest_avg_vol = _s(avg_vol_20.iloc[-1]) if not avg_vol_20.isna().all() else latest_vol

    # Price momentum
    def pct_change_n(n: int) -> float:
        if len(close) > n:
            return float((close.iloc[-1] / close.iloc[-n] - 1) * 100)
        return 0.0

    mom_1m = pct_change_n(21)
    mom_3m = pct_change_n(63)
    mom_6m = pct_change_n(126)

    # 52-week high / low
    high_col = df["High"].squeeze()
    low_col = df["Low"].squeeze()
    high_52w = _s(high_col.rolling(252).max().iloc[-1]) if len(df) >= 252 else _s(high_col.max())
    low_52w = _s(low_col.rolling(252).min().iloc[-1]) if len(df) >= 252 else _s(low_col.min())

    # Average True Range (ATR) for volatility
    tr = pd.concat([
        high_col - low_col,
        (high_col - close.shift(1)).abs(),
        (low_col - close.shift(1)).abs(),
    ], axis=1).max(axis=1)
    atr = _s(tr.rolling(14).mean().iloc[-1]) if len(tr) >= 14 else 0.0
    atr_pct = (atr / latest_close * 100) if latest_close > 0 else 0.0

    return {
        "close": latest_close,
        "rsi": latest_rsi,
        "macd": latest_macd,
        "macd_signal": latest_signal,
        "macd_hist": latest_hist,
        "bb_upper": latest_bb_upper,
        "bb_lower": latest_bb_lower,
        "ma20": latest_ma20,
        "ma50": latest_ma50,
        "ma200": latest_ma200,
        "volume": latest_vol,
        "avg_vol_20": latest_avg_vol,
        "mom_1m": mom_1m,
        "mom_3m": mom_3m,
        "mom_6m": mom_6m,
        "high_52w": high_52w,
        "low_52w": low_52w,
        "atr_pct": atr_pct,
    }


# ---------------------------------------------------------------------------
# Scoring engine
# ---------------------------------------------------------------------------

def score_technical(ind: dict, tech_weight: float) -> tuple[float, dict]:
    """Return weighted technical score (0-100) and component breakdown."""
    scores: dict[str, float] = {}

    # RSI: ideal buy zone 35-55, penalise overbought (>70) and oversold (<30)
    rsi = ind["rsi"]
    if 35 <= rsi <= 55:
        scores["RSI"] = 100.0
    elif 55 < rsi <= 70:
        scores["RSI"] = 100 - (rsi - 55) * (100 / 15)
    elif 30 <= rsi < 35:
        scores["RSI"] = 60.0 + (rsi - 30) * 8
    elif rsi > 70:
        scores["RSI"] = max(0, 100 - (rsi - 55) * 5)
    else:
        scores["RSI"] = max(0, rsi * 2)

    # MACD: histogram positive and growing = bullish
    if ind["macd_hist"] > 0 and ind["macd"] > ind["macd_signal"]:
        scores["MACD"] = 100.0
    elif ind["macd_hist"] > 0:
        scores["MACD"] = 70.0
    elif ind["macd_hist"] < 0 and ind["macd"] > ind["macd_signal"]:
        scores["MACD"] = 50.0  # potential bullish crossover
    else:
        scores["MACD"] = 20.0

    # Moving average trend
    close = ind["close"]
    above_ma50 = close > ind["ma50"]
    above_ma200 = close > ind["ma200"]
    golden_cross = ind["ma50"] > ind["ma200"]
    if above_ma50 and above_ma200 and golden_cross:
        scores["MA_Trend"] = 100.0
    elif above_ma50 and golden_cross:
        scores["MA_Trend"] = 80.0
    elif above_ma50:
        scores["MA_Trend"] = 60.0
    elif above_ma200:
        scores["MA_Trend"] = 40.0
    else:
        scores["MA_Trend"] = 20.0

    # Price position within Bollinger Bands (lower = better entry)
    bb_range = ind["bb_upper"] - ind["bb_lower"]
    if bb_range > 0:
        bb_pos = (close - ind["bb_lower"]) / bb_range  # 0=bottom, 1=top
        scores["BB_Position"] = max(0, min(100, (1 - bb_pos) * 100))
    else:
        scores["BB_Position"] = 50.0

    # Momentum composite (6M weighted more)
    mom_score = (ind["mom_1m"] * 0.2 + ind["mom_3m"] * 0.3 + ind["mom_6m"] * 0.5)
    # Normalize: +30% momentum = 100, -30% = 0
    scores["Momentum"] = max(0, min(100, (mom_score + 30) / 60 * 100))

    # Volume surge (high volume confirms trend)
    if ind["avg_vol_20"] > 0:
        vol_ratio = ind["volume"] / ind["avg_vol_20"]
        scores["Volume"] = min(100, vol_ratio * 50)
    else:
        scores["Volume"] = 50.0

    # 52-week proximity to low (value opportunity)
    w52_range = ind["high_52w"] - ind["low_52w"]
    if w52_range > 0:
        pos_52w = (close - ind["low_52w"]) / w52_range
        scores["52W_Position"] = max(0, min(100, (1 - pos_52w) * 60 + 20))
    else:
        scores["52W_Position"] = 50.0

    weights = {
        "RSI": 0.20,
        "MACD": 0.20,
        "MA_Trend": 0.20,
        "BB_Position": 0.10,
        "Momentum": 0.15,
        "Volume": 0.05,
        "52W_Position": 0.10,
    }
    total = sum(scores[k] * weights[k] for k in scores)
    return round(total * tech_weight, 2), scores


def score_fundamental(fund: dict, fund_weight: float) -> tuple[float, dict]:
    """Return weighted fundamental score (0-100) and component breakdown."""
    scores: dict[str, float] = {}

    # P/E ratio (lower is better; ideal 10-25, penalise negative / very high)
    pe = fund.get("pe_ratio")
    if pe is None or pe <= 0:
        scores["PE_Ratio"] = 30.0
    elif pe <= 15:
        scores["PE_Ratio"] = 100.0
    elif pe <= 25:
        scores["PE_Ratio"] = 80.0
    elif pe <= 40:
        scores["PE_Ratio"] = 50.0
    elif pe <= 60:
        scores["PE_Ratio"] = 30.0
    else:
        scores["PE_Ratio"] = 10.0

    # P/B ratio (lower is better; ideal < 3)
    pb = fund.get("pb_ratio")
    if pb is None or pb <= 0:
        scores["PB_Ratio"] = 30.0
    elif pb <= 1:
        scores["PB_Ratio"] = 100.0
    elif pb <= 3:
        scores["PB_Ratio"] = 80.0
    elif pb <= 6:
        scores["PB_Ratio"] = 50.0
    else:
        scores["PB_Ratio"] = 20.0

    # Revenue growth (higher is better)
    rev_growth = fund.get("revenue_growth") or 0.0
    scores["Revenue_Growth"] = max(0, min(100, (rev_growth + 10) / 40 * 100))

    # Profit margins (higher is better)
    margins = fund.get("profit_margins") or 0.0
    scores["Profit_Margins"] = max(0, min(100, margins * 3))

    # ROE (return on equity; higher is better)
    roe = fund.get("roe") or 0.0
    scores["ROE"] = max(0, min(100, roe * 4))

    # Debt-to-equity (lower is better)
    de = fund.get("debt_to_equity")
    if de is None:
        scores["Debt_Equity"] = 50.0
    elif de <= 0.3:
        scores["Debt_Equity"] = 100.0
    elif de <= 1.0:
        scores["Debt_Equity"] = 70.0
    elif de <= 2.0:
        scores["Debt_Equity"] = 40.0
    else:
        scores["Debt_Equity"] = 10.0

    # Dividend yield (bonus; modest yield preferred)
    dy = fund.get("dividend_yield") or 0.0
    if 1.5 <= dy <= 5.0:
        scores["Dividend_Yield"] = 100.0
    elif dy > 5.0:
        scores["Dividend_Yield"] = 60.0
    elif dy > 0:
        scores["Dividend_Yield"] = 50.0
    else:
        scores["Dividend_Yield"] = 30.0

    weights = {
        "PE_Ratio": 0.25,
        "PB_Ratio": 0.15,
        "Revenue_Growth": 0.20,
        "Profit_Margins": 0.15,
        "ROE": 0.15,
        "Debt_Equity": 0.05,
        "Dividend_Yield": 0.05,
    }
    total = sum(scores[k] * weights[k] for k in scores)
    return round(total * fund_weight, 2), scores


def classify_risk(ind: dict, fund: dict) -> str:
    """Classify stock risk level based on volatility and debt."""
    atr_pct = ind.get("atr_pct", 0)
    de = fund.get("debt_to_equity") or 0
    market_cap = fund.get("market_cap") or 0

    risk_score = 0
    if atr_pct > 3.0:
        risk_score += 2
    elif atr_pct > 1.5:
        risk_score += 1

    if de > 2.0:
        risk_score += 2
    elif de > 1.0:
        risk_score += 1

    if market_cap < 10_000_000_000:  # < 10B INR ~ small-cap
        risk_score += 2
    elif market_cap < 50_000_000_000:
        risk_score += 1

    if risk_score >= 4:
        return "High"
    elif risk_score >= 2:
        return "Medium"
    return "Low"


# ---------------------------------------------------------------------------
# Parallel stock analysis
# ---------------------------------------------------------------------------

def analyze_stock(ticker: str, company_lookup: dict[str, str],
                  tech_weight: float, fund_weight: float) -> dict | None:
    """Fetch, compute and score a single stock. Returns None on failure."""
    df = fetch_price_history(ticker)
    if df.empty or len(df) < 50:
        return None
    fund = fetch_fundamentals(ticker)
    ind = compute_indicators(df)
    tech_score, tech_breakdown = score_technical(ind, tech_weight)
    fund_score, fund_breakdown = score_fundamental(fund, fund_weight)
    total_score = round(tech_score + fund_score, 2)
    risk = classify_risk(ind, fund)

    return {
        "ticker": ticker,
        "name": company_lookup.get(ticker, fund.get("name", ticker)),
        "sector": fund.get("sector", "Unknown"),
        "close": ind["close"],
        "rsi": ind["rsi"],
        "mom_1m": ind["mom_1m"],
        "mom_3m": ind["mom_3m"],
        "mom_6m": ind["mom_6m"],
        "pe_ratio": fund.get("pe_ratio"),
        "pb_ratio": fund.get("pb_ratio"),
        "roe": fund.get("roe"),
        "revenue_growth": fund.get("revenue_growth"),
        "profit_margins": fund.get("profit_margins"),
        "dividend_yield": fund.get("dividend_yield"),
        "market_cap": fund.get("market_cap"),
        "debt_to_equity": fund.get("debt_to_equity"),
        "atr_pct": ind["atr_pct"],
        "risk_level": risk,
        "tech_score": tech_score,
        "fund_score": fund_score,
        "total_score": total_score,
        "tech_breakdown": tech_breakdown,
        "fund_breakdown": fund_breakdown,
        "indicators": ind,
        "df": df,
    }


def run_analysis(tickers: list[str], company_lookup: dict[str, str],
                 tech_weight: float, fund_weight: float,
                 max_workers: int = 12) -> list[dict]:
    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(analyze_stock, t, company_lookup, tech_weight, fund_weight): t
                   for t in tickers}
        for future in as_completed(futures):
            res = future.result()
            if res is not None:
                results.append(res)
    return sorted(results, key=lambda x: x["total_score"], reverse=True)


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def fmt_cap(cap: float | None) -> str:
    if cap is None:
        return "N/A"
    if cap >= 1e12:
        return f"₹{cap/1e12:.1f}T"
    if cap >= 1e9:
        return f"₹{cap/1e9:.1f}B"
    if cap >= 1e7:
        return f"₹{cap/1e7:.1f}Cr"
    return f"₹{cap:,.0f}"


def risk_badge(level: str) -> str:
    colors = {"Low": "🟢", "Medium": "🟡", "High": "🔴"}
    return f"{colors.get(level, '⚪')} {level}"


def score_bar(score: float, max_score: float = 100.0) -> str:
    pct = min(100, score / max_score * 100)
    filled = int(pct / 10)
    return "█" * filled + "░" * (10 - filled)


# ---------------------------------------------------------------------------
# Chart helpers
# ---------------------------------------------------------------------------

def candlestick_chart(stock: dict) -> go.Figure:
    df = stock["df"].tail(120)
    ind = stock["indicators"]
    name = stock["name"]

    fig = go.Figure()

    # Candlesticks
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"],
        name=name, increasing_line_color="#26a69a",
        decreasing_line_color="#ef5350"
    ))

    # Moving averages
    close = df["Close"]
    fig.add_trace(go.Scatter(
        x=df.index, y=close.rolling(20).mean(),
        name="MA20", line=dict(color="#ffa726", width=1.2)
    ))
    fig.add_trace(go.Scatter(
        x=df.index, y=close.rolling(50).mean(),
        name="MA50", line=dict(color="#29b6f6", width=1.2)
    ))
    if len(df) >= 200:
        fig.add_trace(go.Scatter(
            x=df.index, y=close.rolling(200).mean(),
            name="MA200", line=dict(color="#ab47bc", width=1.2)
        ))

    fig.update_layout(
        title=f"{name} - Price Chart (120 Days)",
        xaxis_rangeslider_visible=False,
        height=420,
        template="plotly_dark",
        legend=dict(orientation="h", y=1.02),
        margin=dict(l=40, r=20, t=60, b=30),
    )
    return fig


def score_radar_chart(stock: dict) -> go.Figure:
    tech = stock["tech_breakdown"]
    fund = stock["fund_breakdown"]
    all_scores = {**tech, **fund}
    labels = list(all_scores.keys())
    values = [all_scores[k] for k in labels]
    values_closed = values + [values[0]]
    labels_closed = labels + [labels[0]]

    fig = go.Figure(go.Scatterpolar(
        r=values_closed, theta=labels_closed,
        fill="toself", fillcolor="rgba(38,166,154,0.3)",
        line=dict(color="#26a69a", width=2),
        name="Score",
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False, height=360,
        template="plotly_dark",
        title=f"{stock['name']} - Score Breakdown",
        margin=dict(l=30, r=30, t=60, b=30),
    )
    return fig


def momentum_bar_chart(results: list[dict]) -> go.Figure:
    top10 = results[:10]
    names = [r["name"] for r in top10]
    m1 = [r["mom_1m"] for r in top10]
    m3 = [r["mom_3m"] for r in top10]
    m6 = [r["mom_6m"] for r in top10]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="1 Month", x=names, y=m1,
                         marker_color="#ffa726"))
    fig.add_trace(go.Bar(name="3 Months", x=names, y=m3,
                         marker_color="#29b6f6"))
    fig.add_trace(go.Bar(name="6 Months", x=names, y=m6,
                         marker_color="#26a69a"))
    fig.update_layout(
        barmode="group", title="Price Momentum - Top 10 Picks",
        yaxis_title="Return (%)", height=380,
        template="plotly_dark",
        legend=dict(orientation="h", y=1.02),
        margin=dict(l=40, r=20, t=60, b=80),
        xaxis_tickangle=-30,
    )
    return fig


def score_comparison_chart(results: list[dict]) -> go.Figure:
    top10 = results[:10]
    names = [r["name"] for r in top10]
    tech = [r["tech_score"] for r in top10]
    fund = [r["fund_score"] for r in top10]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Technical", x=names, y=tech,
                         marker_color="#29b6f6"))
    fig.add_trace(go.Bar(name="Fundamental", x=names, y=fund,
                         marker_color="#26a69a"))
    fig.update_layout(
        barmode="stack", title="Technical vs Fundamental Score - Top 10",
        yaxis_title="Score", height=380,
        template="plotly_dark",
        legend=dict(orientation="h", y=1.02),
        margin=dict(l=40, r=20, t=60, b=80),
        xaxis_tickangle=-30,
    )
    return fig


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(
        page_title="Indian Stock Analyzer",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Custom CSS
    st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #252d3d);
        border: 1px solid #2d3561;
        border-radius: 10px;
        padding: 16px;
        margin: 6px 0;
    }
    .rank-badge {
        font-size: 2rem;
        font-weight: bold;
        color: #ffd700;
    }
    .score-total {
        font-size: 1.8rem;
        font-weight: bold;
        color: #26a69a;
    }
    </style>
    """, unsafe_allow_html=True)

    # Header
    st.title("📈 Indian Stock Market Analyzer")
    st.caption("Real-time technical & fundamental analysis powered by NSE data via Yahoo Finance")

    # --------------- Sidebar ---------------
    with st.sidebar:
        st.header("⚙️ Analysis Settings")

        universe_mode = st.selectbox(
            "Stock Universe",
            ["NIFTY 500 (Live)", "Curated NSE Set (Fast)"],
            index=0,
        )

        selected_universe: dict[str, str]
        universe_label = universe_mode
        if universe_mode == "NIFTY 500 (Live)":
            nifty500_universe = fetch_nifty500_universe()
            if not nifty500_universe:
                # Recover from cached transient failures by retrying once.
                fetch_nifty500_universe.clear()
                nifty500_universe = fetch_nifty500_universe()
            if nifty500_universe:
                selected_universe = nifty500_universe
                st.caption(f"Loaded {len(selected_universe)} NIFTY 500 constituents.")
            else:
                local_snapshot = load_local_nifty500_snapshot()
                if local_snapshot:
                    selected_universe = local_snapshot
                    universe_label = "NIFTY 500 (Local Snapshot)"
                    st.info(f"Live source unavailable. Loaded local NIFTY 500 snapshot with {len(selected_universe)} stocks.")
                else:
                    selected_universe = STOCK_UNIVERSE
                    universe_label = "Curated NSE Set (NIFTY 500 fallback)"
                    st.warning("Could not load NIFTY 500 live/snapshot sources. Using curated fallback universe.")
        else:
            sector = st.selectbox("Sector Filter", list(SECTOR_MAP.keys()), index=0)
            selected_tickers = SECTOR_MAP[sector]
            selected_universe = {t: STOCK_UNIVERSE.get(t, t) for t in selected_tickers}

        selected_tickers = list(selected_universe.keys())

        st.markdown("---")
        st.subheader("Scale")
        max_stock_count = len(selected_tickers)
        default_count = max_stock_count if max_stock_count <= 500 else 500
        stocks_to_analyze = st.slider(
            "Stocks to Analyze",
            min_value=10,
            max_value=max_stock_count,
            value=default_count,
            step=10,
        )
        max_workers = st.slider("Parallel Workers", 6, 24, 12, step=2)

        st.markdown("---")
        st.subheader("Scoring Weights")
        tech_pct = st.slider("Technical Weight (%)", 20, 80, 50, step=5)
        fund_pct = 100 - tech_pct
        st.info(f"Technical: **{tech_pct}%** | Fundamental: **{fund_pct}%**")
        tech_weight = tech_pct / 100
        fund_weight = fund_pct / 100

        st.markdown("---")
        st.subheader("Risk Filter")
        risk_filter = st.multiselect(
            "Show Risk Levels",
            ["Low", "Medium", "High"],
            default=["Low", "Medium", "High"],
        )

        st.markdown("---")
        run_btn = st.button("🔍 Run Analysis", type="primary", use_container_width=True)
        st.caption("⏱️ NIFTY 500 analysis can take several minutes depending on network/API speed.")

        st.markdown("---")
        st.markdown("**Data Source**: Yahoo Finance (NSE)")
        st.markdown("**Indicators**: RSI, MACD, Bollinger Bands, Moving Averages")
        st.markdown("**Fundamentals**: P/E, P/B, ROE, Revenue Growth")
        st.markdown("---")
        st.warning("⚠️ This tool is for educational purposes only. Not financial advice.")

    # --------------- Main content ---------------
    if not run_btn:
        # Landing / instructions
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            ### 📊 Technical Analysis
            - RSI (Relative Strength Index)
            - MACD & Signal line
            - Bollinger Bands
            - MA20 / MA50 / MA200
            - Price momentum (1M, 3M, 6M)
            """)
        with col2:
            st.markdown("""
            ### 📋 Fundamental Analysis
            - Price-to-Earnings (P/E) ratio
            - Price-to-Book (P/B) ratio
            - Return on Equity (ROE)
            - Revenue & profit growth
            - Debt-to-Equity ratio
            - Dividend yield
            """)
        with col3:
            st.markdown("""
            ### 🏆 How Scoring Works
            - Each metric scored 0–100
            - Weighted composite score
            - Top 10 ranked by total score
            - Risk classified: Low / Medium / High
            - Customise tech vs fundamental weight
            """)
        st.info("👈 Configure settings in the sidebar and click **Run Analysis** to get started.")
        return

    # --------------- Run analysis ---------------
    run_tickers = selected_tickers[:stocks_to_analyze]
    with st.spinner(f"Analysing {len(run_tickers)} stocks from {universe_label}..."):
        progress = st.progress(0)
        # Use a simple approach: run all at once, update progress after
        results_all = run_analysis(
            run_tickers,
            selected_universe,
            tech_weight,
            fund_weight,
            max_workers=max_workers,
        )
        progress.progress(100)

    # Apply risk filter
    results = [r for r in results_all if r["risk_level"] in risk_filter]

    if not results:
        st.error("No stocks matched your filters. Try adjusting the risk filter.")
        return

    top10 = results[:10]

    st.success(f"✅ Analysed **{len(results_all)}** stocks. Showing top **{min(10, len(results))}** picks.")

    # --------------- Summary charts ---------------
    st.markdown("---")
    tab_overview, tab_scores, tab_momentum, tab_details = st.tabs(
        ["🏆 Top 10 Overview", "📊 Score Breakdown", "📈 Momentum", "🔍 Stock Details"]
    )

    with tab_overview:
        # Score comparison chart
        st.plotly_chart(
            score_comparison_chart(results),
            use_container_width=True,
            key="score_comparison_overview",
        )

        st.markdown("### Top 10 Investment Opportunities")
        # Summary table
        table_data = []
        for i, r in enumerate(top10):
            table_data.append({
                "Rank": f"#{i+1}",
                "Company": r["name"],
                "Ticker": r["ticker"],
                "Price (₹)": f"₹{r['close']:,.1f}",
                "Total Score": f"{r['total_score']:.1f}",
                "Tech Score": f"{r['tech_score']:.1f}",
                "Fund Score": f"{r['fund_score']:.1f}",
                "RSI": f"{r['rsi']:.1f}",
                "P/E": f"{r['pe_ratio']:.1f}" if r["pe_ratio"] else "N/A",
                "ROE (%)": f"{r['roe']:.1f}%" if r["roe"] else "N/A",
                "Risk": risk_badge(r["risk_level"]),
                "Mkt Cap": fmt_cap(r["market_cap"]),
            })

        df_table = pd.DataFrame(table_data)
        st.dataframe(df_table, use_container_width=True, hide_index=True)

    with tab_scores:
        st.plotly_chart(
            score_comparison_chart(results),
            use_container_width=True,
            key="score_comparison_scores",
        )

        # Sector distribution
        sector_counts: dict[str, int] = {}
        for r in top10:
            sec = r["sector"]
            sector_counts[sec] = sector_counts.get(sec, 0) + 1
        pie_fig = px.pie(
            names=list(sector_counts.keys()),
            values=list(sector_counts.values()),
            title="Top 10 Sector Distribution",
            template="plotly_dark",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        pie_fig.update_layout(height=350, margin=dict(t=60, b=20))
        st.plotly_chart(pie_fig, use_container_width=True, key="sector_distribution_pie")

    with tab_momentum:
        st.plotly_chart(momentum_bar_chart(results), use_container_width=True, key="momentum_bars")

        # RSI scatter
        rsi_fig = go.Figure()
        rsi_fig.add_trace(go.Scatter(
            x=[r["name"] for r in top10],
            y=[r["rsi"] for r in top10],
            mode="markers+text",
            marker=dict(
                size=16,
                color=[r["rsi"] for r in top10],
                colorscale="RdYlGn_r",
                cmin=30, cmax=70,
                showscale=True,
                colorbar=dict(title="RSI"),
            ),
            text=[f"{r['rsi']:.1f}" for r in top10],
            textposition="top center",
        ))
        rsi_fig.add_hline(y=70, line_dash="dash", line_color="red",
                          annotation_text="Overbought (70)")
        rsi_fig.add_hline(y=30, line_dash="dash", line_color="green",
                          annotation_text="Oversold (30)")
        rsi_fig.update_layout(
            title="RSI Levels - Top 10 Picks",
            yaxis=dict(range=[0, 100], title="RSI"),
            template="plotly_dark",
            height=360,
            margin=dict(l=40, r=20, t=60, b=80),
            xaxis_tickangle=-30,
        )
        st.plotly_chart(rsi_fig, use_container_width=True, key="rsi_scatter")

    with tab_details:
        selected_name = st.selectbox(
            "Select stock for detailed view",
            [r["name"] for r in top10],
            index=0,
        )
        stock = next(r for r in top10 if r["name"] == selected_name)

        # Top KPIs
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Total Score", f"{stock['total_score']:.1f}/100")
        k2.metric("Current Price", f"₹{stock['close']:,.1f}")
        k3.metric("RSI", f"{stock['rsi']:.1f}")
        k4.metric("Risk Level", stock["risk_level"])
        k5.metric("Market Cap", fmt_cap(stock["market_cap"]))

        col_chart, col_radar = st.columns([3, 2])
        with col_chart:
            st.plotly_chart(candlestick_chart(stock), use_container_width=True, key="stock_candlestick")
        with col_radar:
            st.plotly_chart(score_radar_chart(stock), use_container_width=True, key="stock_score_radar")

        # Metrics table
        st.markdown("#### Fundamental Metrics")
        fund_table = {
            "Metric": ["P/E Ratio", "P/B Ratio", "ROE", "Revenue Growth",
                       "Profit Margin", "Debt/Equity", "Dividend Yield"],
            "Value": [
                f"{stock['pe_ratio']:.1f}x" if stock["pe_ratio"] else "N/A",
                f"{stock['pb_ratio']:.2f}x" if stock["pb_ratio"] else "N/A",
                f"{stock['roe']:.1f}%" if stock["roe"] else "N/A",
                f"{stock['revenue_growth']:.1f}%" if stock["revenue_growth"] is not None else "N/A",
                f"{stock['profit_margins']:.1f}%" if stock["profit_margins"] else "N/A",
                f"{stock['debt_to_equity']:.2f}" if stock["debt_to_equity"] else "N/A",
                f"{stock['dividend_yield']:.2f}%" if stock["dividend_yield"] else "N/A",
            ],
        }
        st.dataframe(pd.DataFrame(fund_table), use_container_width=True, hide_index=True)

        st.markdown("#### Technical Indicators")
        ind = stock["indicators"]
        tech_table = {
            "Indicator": ["RSI (14)", "MACD", "MACD Signal", "MA20", "MA50", "MA200",
                          "ATR %", "1M Return", "3M Return", "6M Return"],
            "Value": [
                f"{ind['rsi']:.1f}",
                f"{ind['macd']:.2f}",
                f"{ind['macd_signal']:.2f}",
                f"₹{ind['ma20']:.1f}",
                f"₹{ind['ma50']:.1f}",
                f"₹{ind['ma200']:.1f}",
                f"{ind['atr_pct']:.2f}%",
                f"{ind['mom_1m']:.1f}%",
                f"{ind['mom_3m']:.1f}%",
                f"{ind['mom_6m']:.1f}%",
            ],
        }
        st.dataframe(pd.DataFrame(tech_table), use_container_width=True, hide_index=True)

    # Full ranked list
    st.markdown("---")
    with st.expander("📋 View Full Ranked List (All Analysed Stocks)"):
        full_table = []
        for i, r in enumerate(results):
            full_table.append({
                "Rank": i + 1,
                "Ticker": r["ticker"],
                "Company": r["name"],
                "Sector": r["sector"],
                "Price (₹)": round(r["close"], 1),
                "Score": r["total_score"],
                "Tech": r["tech_score"],
                "Fund": r["fund_score"],
                "RSI": round(r["rsi"], 1),
                "P/E": round(r["pe_ratio"], 1) if r["pe_ratio"] else None,
                "ROE %": round(r["roe"], 1) if r["roe"] else None,
                "Risk": r["risk_level"],
            })
        st.dataframe(pd.DataFrame(full_table), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
