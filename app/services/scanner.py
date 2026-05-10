"""Bullish-stock scanner: applies the screen on top of indicator values."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, List, Optional

import pandas as pd

from .data import fetch_history
from .indicators import macd, rsi, sma
from .nse import fetch_nifty50_symbols

logger = logging.getLogger(__name__)


@dataclass
class ScanRow:
    symbol: str
    close: float
    rsi: float
    macd: float
    signal: float
    hist: float
    macd_cross_up: bool
    macd_cross_age_days: int
    dma50: float
    dma200: float
    price_above_dma50: bool
    price_above_dma200: bool
    dma50_above_dma200: bool
    volume: float
    avg_vol_20: float
    volume_strength: float
    notes: str
    bullish: bool


@dataclass
class ScanResult:
    generated_at: str
    rsi_threshold: float
    total_universe: int
    total_bullish: int
    rows: List[Dict]

    @property
    def bullish_rows(self) -> List[Dict]:
        return [r for r in self.rows if r.get("bullish")]


def _safe_last(series: pd.Series) -> Optional[float]:
    if series is None or series.empty:
        return None
    val = series.iloc[-1]
    if pd.isna(val):
        return None
    return float(val)


def evaluate_symbol(
    symbol: str,
    df: pd.DataFrame,
    rsi_threshold: float,
    cross_lookback: int = 5,
) -> Optional[ScanRow]:
    if df is None or df.empty or len(df) < 60:
        return None

    close = df["close"]
    volume = df["volume"] if "volume" in df.columns else pd.Series(dtype=float)

    rsi_series = rsi(close, period=14)
    macd_df = macd(close)
    dma50_series = sma(close, 50)
    dma200_series = sma(close, 200)
    avg_vol_20 = volume.rolling(20).mean() if not volume.empty else pd.Series(dtype=float)

    last_close = _safe_last(close)
    last_rsi = _safe_last(rsi_series)
    last_macd = _safe_last(macd_df["macd"])
    last_signal = _safe_last(macd_df["signal"])
    last_hist = _safe_last(macd_df["hist"])
    last_dma50 = _safe_last(dma50_series)
    last_dma200 = _safe_last(dma200_series)
    last_volume = _safe_last(volume) if not volume.empty else 0.0
    last_avg_vol = _safe_last(avg_vol_20) if not avg_vol_20.empty else 0.0

    if None in (last_close, last_rsi, last_macd, last_signal, last_dma50, last_dma200):
        return None

    # MACD upward crossover within the lookback window: at any of the last N
    # candles, the MACD line crossed from <= signal to > signal, AND the line
    # is still above the signal today.
    macd_series = macd_df["macd"].dropna()
    signal_series = macd_df["signal"].dropna()
    macd_cross_up = False
    macd_cross_age_days = -1
    if len(macd_series) >= 2 and len(signal_series) >= 2 and last_macd > last_signal:
        window = max(1, int(cross_lookback))
        # Iterate from most recent crossover backward.
        for offset in range(1, min(window, len(macd_series) - 1) + 1):
            cur_m = macd_series.iloc[-offset]
            cur_s = signal_series.iloc[-offset]
            prev_m = macd_series.iloc[-offset - 1]
            prev_s = signal_series.iloc[-offset - 1]
            if pd.isna(cur_m) or pd.isna(cur_s) or pd.isna(prev_m) or pd.isna(prev_s):
                continue
            if prev_m <= prev_s and cur_m > cur_s:
                macd_cross_up = True
                macd_cross_age_days = offset - 1  # 0 = today
                break

    price_above_dma50 = last_close > last_dma50
    price_above_dma200 = last_close > last_dma200
    dma50_above_dma200 = last_dma50 > last_dma200

    volume_strength = (last_volume / last_avg_vol) if last_avg_vol else 0.0

    bullish = (
        last_rsi > rsi_threshold
        and macd_cross_up
        and price_above_dma50
        and price_above_dma200
        and dma50_above_dma200
    )

    notes = []
    if last_rsi > rsi_threshold:
        notes.append(f"RSI {last_rsi:.1f} > {rsi_threshold:.0f}")
    if macd_cross_up:
        notes.append("MACD cross up")
    if price_above_dma50 and price_above_dma200:
        notes.append("Price above DMA50 and DMA200")
    if dma50_above_dma200:
        notes.append("DMA50 above DMA200")
    if volume_strength > 1.2:
        notes.append(f"Volume {volume_strength:.2f}x avg")

    return ScanRow(
        symbol=symbol,
        close=last_close,
        rsi=last_rsi,
        macd=last_macd,
        signal=last_signal,
        hist=last_hist or 0.0,
        macd_cross_up=macd_cross_up,
        macd_cross_age_days=macd_cross_age_days,
        dma50=last_dma50,
        dma200=last_dma200,
        price_above_dma50=price_above_dma50,
        price_above_dma200=price_above_dma200,
        dma50_above_dma200=dma50_above_dma200,
        volume=last_volume or 0.0,
        avg_vol_20=last_avg_vol or 0.0,
        volume_strength=volume_strength,
        notes=" | ".join(notes),
        bullish=bool(bullish),
    )


def run_scan(
    rsi_threshold: float = 70.0,
    period: str = "1y",
    interval: str = "1d",
    symbol_limit: int = 0,
    cross_lookback: int = 5,
) -> ScanResult:
    started = time.time()
    symbols = fetch_nifty50_symbols()
    if symbol_limit and symbol_limit > 0:
        symbols = symbols[:symbol_limit]

    history = fetch_history(symbols, period=period, interval=interval)

    rows: List[Dict] = []
    for sym in symbols:
        df = history.get(sym)
        row = (
            evaluate_symbol(sym, df, rsi_threshold, cross_lookback=cross_lookback)
            if df is not None
            else None
        )
        if row is None:
            continue
        rows.append(asdict(row))

    rows.sort(key=lambda r: (not r["bullish"], -r["rsi"]))
    bullish_count = sum(1 for r in rows if r["bullish"])
    logger.info(
        "Scan complete in %.1fs: %d evaluated, %d bullish",
        time.time() - started, len(rows), bullish_count,
    )

    return ScanResult(
        generated_at=datetime.utcnow().isoformat(timespec="seconds") + "Z",
        rsi_threshold=rsi_threshold,
        total_universe=len(symbols),
        total_bullish=bullish_count,
        rows=rows,
    )
