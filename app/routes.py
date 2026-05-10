from __future__ import annotations

import csv
import io
import logging
import time
from threading import Lock
from typing import Optional

from flask import Blueprint, Response, current_app, jsonify, render_template, request

from .services.scanner import ScanResult, run_scan

logger = logging.getLogger(__name__)
bp = Blueprint("main", __name__)

_cache_lock = Lock()
_cache: dict = {"result": None, "ts": 0.0, "key": None}


def _get_scan(rsi_threshold: float, cross_lookback: int, force: bool = False) -> ScanResult:
    cfg = current_app.config
    ttl = int(cfg.get("SCAN_CACHE_TTL_SECONDS", 900))
    period = cfg.get("HISTORY_PERIOD", "1y")
    interval = cfg.get("HISTORY_INTERVAL", "1d")
    symbol_limit = int(cfg.get("SYMBOL_LIMIT", 0))
    key = (rsi_threshold, period, interval, symbol_limit, cross_lookback)

    with _cache_lock:
        now = time.time()
        cached: Optional[ScanResult] = _cache["result"]
        if (
            not force
            and cached is not None
            and _cache["key"] == key
            and (now - _cache["ts"]) < ttl
        ):
            return cached

        result = run_scan(
            rsi_threshold=rsi_threshold,
            period=period,
            interval=interval,
            symbol_limit=symbol_limit,
            cross_lookback=cross_lookback,
        )
        _cache.update(result=result, ts=now, key=key)
        return result


def _parse_threshold() -> float:
    raw = request.args.get("rsi", type=float)
    if raw is None:
        return float(current_app.config.get("RSI_THRESHOLD", 70))
    return max(0.0, min(100.0, raw))


def _parse_cross_lookback() -> int:
    raw = request.args.get("cross", type=int)
    if raw is None:
        return int(current_app.config.get("MACD_CROSS_LOOKBACK", 5))
    return max(1, min(60, raw))


@bp.route("/")
def dashboard():
    rsi_threshold = _parse_threshold()
    cross_lookback = _parse_cross_lookback()
    force = request.args.get("refresh") == "1"
    try:
        result = _get_scan(rsi_threshold, cross_lookback, force=force)
        error = None
    except Exception as exc:  # noqa: BLE001
        logger.exception("Scan failed")
        result = None
        error = str(exc)

    bullish_rows = result.bullish_rows if result else []
    avg_rsi = (
        sum(r["rsi"] for r in bullish_rows) / len(bullish_rows)
        if bullish_rows
        else 0.0
    )
    strongest_spread = (
        max(((r["macd"] - r["signal"]) for r in bullish_rows), default=0.0)
        if bullish_rows
        else 0.0
    )

    return render_template(
        "dashboard.html",
        result=result,
        rows=bullish_rows,
        all_rows=result.rows if result else [],
        rsi_threshold=rsi_threshold,
        cross_lookback=cross_lookback,
        avg_rsi=avg_rsi,
        strongest_spread=strongest_spread,
        error=error,
    )


@bp.route("/api/scan")
def api_scan():
    rsi_threshold = _parse_threshold()
    cross_lookback = _parse_cross_lookback()
    force = request.args.get("refresh") == "1"
    result = _get_scan(rsi_threshold, cross_lookback, force=force)
    return jsonify(
        generated_at=result.generated_at,
        rsi_threshold=result.rsi_threshold,
        total_universe=result.total_universe,
        total_bullish=result.total_bullish,
        rows=result.rows,
    )


@bp.route("/api/stock/<symbol>")
def api_stock(symbol: str):
    rsi_threshold = _parse_threshold()
    cross_lookback = _parse_cross_lookback()
    result = _get_scan(rsi_threshold, cross_lookback)
    for row in result.rows:
        if row["symbol"].upper() == symbol.upper():
            return jsonify(row)
    return jsonify(error="not_found"), 404


@bp.route("/export.csv")
def export_csv():
    rsi_threshold = _parse_threshold()
    cross_lookback = _parse_cross_lookback()
    only_bullish = request.args.get("bullish", "1") == "1"
    result = _get_scan(rsi_threshold, cross_lookback)
    rows = result.bullish_rows if only_bullish else result.rows

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "symbol", "close", "rsi", "macd", "signal", "hist",
        "macd_cross_up", "dma50", "dma200",
        "price_above_dma50", "price_above_dma200", "dma50_above_dma200",
        "volume", "avg_vol_20", "volume_strength", "notes", "bullish",
    ])
    for r in rows:
        writer.writerow([
            r["symbol"], f"{r['close']:.2f}", f"{r['rsi']:.2f}",
            f"{r['macd']:.4f}", f"{r['signal']:.4f}", f"{r['hist']:.4f}",
            r["macd_cross_up"], f"{r['dma50']:.2f}", f"{r['dma200']:.2f}",
            r["price_above_dma50"], r["price_above_dma200"], r["dma50_above_dma200"],
            f"{r['volume']:.0f}", f"{r['avg_vol_20']:.0f}", f"{r['volume_strength']:.2f}",
            r["notes"], r["bullish"],
        ])

    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=bullish_nifty50.csv"},
    )
