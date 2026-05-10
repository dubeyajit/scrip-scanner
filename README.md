# Nifty 50 Bullish Scanner (Flask)

Flask web app that scans the Nifty 50 universe and lists bullish stocks where:

- RSI(14) > 70
- MACD line crossed above signal line on the latest completed day
- Current price > DMA 50 and DMA 200
- DMA 50 > DMA 200

Data sources: NSE India (constituents) and Yahoo Finance (daily OHLCV).

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000.

## Useful environment variables

| Variable                  | Default | Purpose                               |
|---------------------------|---------|---------------------------------------|
| `RSI_THRESHOLD`           | `70`    | RSI cutoff for bullish flag           |
| `HISTORY_PERIOD`          | `1y`    | yfinance history window               |
| `HISTORY_INTERVAL`        | `1d`    | yfinance candle interval              |
| `SCAN_CACHE_TTL_SECONDS`  | `900`   | Cache lifetime of last scan           |
| `SYMBOL_LIMIT`            | `0`     | Limit symbols (0 = all). Useful for tests |

## Endpoints

- `GET /` — dashboard
- `GET /api/scan` — JSON scan result
- `GET /api/stock/<symbol>` — JSON details for one symbol
- `GET /export.csv` — CSV export

## Notes

- The dashboard caches the last scan in-process. Use the **Refresh data** button to force a re-scan.
- For research and educational use only. Not investment advice.
