from pathlib import Path

import pandas as pd
import yfinance as yf

SP100 = [
    "AAPL",
    "ABBV",
    "ABT",
    "ACN",
    "ADBE",
    "AMAT",
    "AMD",
    "AMGN",
    "AMT",
    "AMZN",
    "ANET",
    "AVGO",
    "AXP",
    "BA",
    "BAC",
    "BKNG",
    "BLK",
    "BMY",
    "BNY",
    "BRK.B",
    "C",
    "CAT",
    "CMCSA",
    "COF",
    "COP",
    "COST",
    "CRM",
    "CSCO",
    "CVS",
    "CVX",
    "DE",
    "DELL",
    "DHR",
    "DIS",
    "DUK",
    "EMR",
    "FDX",
    "GD",
    "GE",
    "GEV",
    "GILD",
    "GM",
    "GOOG",
    "GOOGL",
    "GS",
    "HD",
    "IBM",
    "INTC",
    "INTU",
    "ISRG",
    "JNJ",
    "JPM",
    "KO",
    "LIN",
    "LLY",
    "LMT",
    "LOW",
    "LRCX",
    "MA",
    "MCD",
    "MDLZ",
    "MDT",
    "META",
    "MMM",
    "MO",
    "MRK",
    "MS",
    "MSFT",
    "MU",
    "NEE",
    "NFLX",
    "NOW",
    "NVDA",
    "ORCL",
    "PANW",
    "PEP",
    "PFE",
    "PG",
    "PLTR",
    "PM",
    "QCOM",
    "RTX",
    "SBUX",
    "SCHW",
    "SNDK",
    "SO",
    "T",
    "TMO",
    "TMUS",
    "TSLA",
    "TXN",
    "UBER",
    "UNH",
    "UNP",
    "UPS",
    "USB",
    "V",
    "VZ",
    "WFC",
    "WMT",
    "XOM",
]

TICKER_FIXES = {"BRK.B": "BRK-B"}
EXCLUDE = ["GOOG"]

START = "2010-01-01"
END = "2026-10-31"
CACHE = Path(__file__).resolve().parent.parent / "data" / "prices.parquet"


def universe() -> list[str]:
    return [TICKER_FIXES.get(t, t) for t in SP100 if t not in EXCLUDE]


def download_prices(tickers: list[str], start: str = START, end: str = END) -> pd.DataFrame:
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    raw = yf.download(tickers, start=start, end=end_exclusive, auto_adjust=True, progress=False)
    return raw["Close"]


def load_prices(refresh: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not refresh:
        return pd.read_parquet(CACHE)
    prices = download_prices(universe())
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    prices.to_parquet(CACHE)
    return prices


def fixed_universe(prices: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    prices = prices.dropna(how="all")
    missing = prices.isna().sum()
    keep = missing[missing == 0].index
    dropped = (
        pd.DataFrame(
            {
                "first_date": prices.apply(pd.Series.first_valid_index),
                "missing_days": missing,
            }
        )
        .loc[missing > 0]
        .sort_values("first_date")
    )
    return prices[keep], dropped


BAD_DAYS = [
    ("TMUS", "2013-05-01"),  # MetroPCS / T-Mobile merger close
    ("DHR", "2016-07-05"),  # Fortive spin-off
    ("T", "2022-04-11"),  # Warner Bros. Discovery spin-off
    ("MMM", "2024-04-01"),  # Solventum spin-off
]


def patch_bad_days(returns: pd.DataFrame) -> pd.DataFrame:
    returns = returns.copy()
    market = returns.median(axis=1)
    for ticker, day in BAD_DAYS:
        returns.loc[day, ticker] = market.loc[day]
    return returns


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.pct_change(fill_method=None).iloc[1:]


def load_returns(refresh: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    prices, dropped = fixed_universe(load_prices(refresh=refresh))
    return patch_bad_days(daily_returns(prices)), dropped
