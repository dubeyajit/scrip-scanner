"""Price-history fetcher built on yfinance."""

from __future__ import annotations

import logging
import os
import warnings
from typing import Dict, List, Optional

import pandas as pd
import yfinance as yf

from .nse import to_yahoo_symbol

logger = logging.getLogger(__name__)


def _build_session():
    """Build a curl_cffi session that works in corporate environments.

    yfinance hard-requires a curl_cffi session. In corporate networks doing
    TLS interception, curl rejects with 'unable to get local issuer
    certificate'. Set YF_INSECURE=1 (default in this app) to disable cert
    verification, or set REQUESTS_CA_BUNDLE to the corporate root CA.
    Returns None if curl_cffi isn't importable, in which case we fall back
    to yfinance's own default session.
    """
    try:
        from curl_cffi import requests as cffi_requests  # type: ignore
    except Exception as exc:  # noqa: BLE001
        logger.warning("curl_cffi not available (%s); using yfinance default session", exc)
        return None

    insecure = os.environ.get("YF_INSECURE", "1") == "1"
    ca_bundle = os.environ.get("REQUESTS_CA_BUNDLE") or os.environ.get("SSL_CERT_FILE")
    verify = ca_bundle if ca_bundle else (not insecure)
    if insecure and not ca_bundle:
        warnings.filterwarnings("ignore", message="Unverified HTTPS request")
        logger.warning("yfinance SSL verification disabled (YF_INSECURE=1)")
    session = cffi_requests.Session(impersonate="chrome", verify=verify)
    return session


def fetch_history(
    symbols: List[str],
    period: str = "1y",
    interval: str = "1d",
) -> Dict[str, pd.DataFrame]:
    """Fetch daily OHLCV per symbol. Returns dict of symbol -> DataFrame."""
    if not symbols:
        return {}

    yahoo_symbols = [to_yahoo_symbol(s) for s in symbols]
    logger.info("Downloading history for %d symbols", len(symbols))

    session = _build_session()
    download_kwargs = dict(
        tickers=yahoo_symbols,
        period=period,
        interval=interval,
        group_by="ticker",
        auto_adjust=False,
        threads=True,
        progress=False,
    )
    if session is not None:
        download_kwargs["session"] = session

    data = yf.download(**download_kwargs)

    out: Dict[str, pd.DataFrame] = {}
    for sym, ysym in zip(symbols, yahoo_symbols):
        try:
            if isinstance(data.columns, pd.MultiIndex):
                if ysym not in data.columns.get_level_values(0):
                    continue
                df = data[ysym].dropna(how="all").copy()
            else:
                df = data.dropna(how="all").copy()
            if df.empty or "Close" not in df.columns:
                continue
            df = df.rename(
                columns={
                    "Open": "open",
                    "High": "high",
                    "Low": "low",
                    "Close": "close",
                    "Adj Close": "adj_close",
                    "Volume": "volume",
                }
            )
            out[sym] = df
        except Exception as exc:  # noqa: BLE001
            logger.warning("Failed to parse history for %s: %s", sym, exc)
            continue

    logger.info("Successfully loaded history for %d/%d symbols", len(out), len(symbols))
    return out
