from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Config:
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    # Scan defaults
    RSI_THRESHOLD: float = float(os.environ.get("RSI_THRESHOLD", 70))
    HISTORY_PERIOD: str = os.environ.get("HISTORY_PERIOD", "1y")
    HISTORY_INTERVAL: str = os.environ.get("HISTORY_INTERVAL", "1d")

    # In-process cache TTL for the latest scan, in seconds
    SCAN_CACHE_TTL_SECONDS: int = int(os.environ.get("SCAN_CACHE_TTL_SECONDS", 900))

    # Limit number of symbols (useful for fast smoke tests). 0 means no limit.
    SYMBOL_LIMIT: int = int(os.environ.get("SYMBOL_LIMIT", 0))

    # MACD crossover lookback window (days). 1 = only today, 20 ≈ last month.
    MACD_CROSS_LOOKBACK: int = int(os.environ.get("MACD_CROSS_LOOKBACK", 20))
