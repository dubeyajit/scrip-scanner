"""Nifty 50 constituent list.

Tries NSE's live API for the latest constituents. Falls back to a hard-coded
list of Nifty 50 symbols (as of 2026) if NSE is unreachable.
"""

from __future__ import annotations

import logging
from typing import List

import requests

logger = logging.getLogger(__name__)

NSE_INDEX_URL = "https://www.nseindia.com/api/equity-stockIndices?index=NIFTY%2050"
NSE_HOME_URL = "https://www.nseindia.com/"

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept": "application/json,text/plain,*/*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/",
}

# Fallback list, kept as a safety net.
NIFTY_50_FALLBACK: List[str] = [
    "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK",
    "BAJAJ-AUTO", "BAJFINANCE", "BAJAJFINSV", "BEL", "BHARTIARTL",
    "CIPLA", "COALINDIA", "DRREDDY", "EICHERMOT", "GRASIM",
    "HCLTECH", "HDFCBANK", "HDFCLIFE", "HEROMOTOCO", "HINDALCO",
    "HINDUNILVR", "ICICIBANK", "INDUSINDBK", "INFY", "ITC",
    "JSWSTEEL", "KOTAKBANK", "LT", "M&M", "MARUTI",
    "NESTLEIND", "NTPC", "ONGC", "POWERGRID", "RELIANCE",
    "SBILIFE", "SBIN", "SHRIRAMFIN", "SUNPHARMA", "TATACONSUM",
    "TATAMOTORS", "TATASTEEL", "TCS", "TECHM", "TITAN",
    "TRENT", "ULTRACEMCO", "UPL", "WIPRO", "ZOMATO",
]


def fetch_nifty50_symbols(timeout: int = 10) -> List[str]:
    """Fetch current Nifty 50 constituent symbols from NSE, with fallback."""
    try:
        session = requests.Session()
        session.headers.update(_HEADERS)
        # Warm-up cookie hit
        session.get(NSE_HOME_URL, timeout=timeout)
        resp = session.get(NSE_INDEX_URL, timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
        symbols = [
            row["symbol"]
            for row in payload.get("data", [])
            if row.get("symbol") and row["symbol"] != "NIFTY 50"
        ]
        if symbols:
            logger.info("Fetched %d Nifty 50 symbols from NSE", len(symbols))
            return symbols
        logger.warning("NSE returned empty Nifty 50 list, using fallback")
    except Exception as exc:  # noqa: BLE001
        logger.warning("NSE fetch failed (%s), using fallback list", exc)

    return list(NIFTY_50_FALLBACK)


def to_yahoo_symbol(symbol: str) -> str:
    """Convert NSE symbol to Yahoo Finance format (e.g. 'RELIANCE' -> 'RELIANCE.NS')."""
    return f"{symbol}.NS"
