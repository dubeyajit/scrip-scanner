# Nifty 50 Bullish Scan

## Master Copilot Prompt

Create a Python application that scans all current Nifty 50 stocks using NSE India as the source of truth. The app must fetch the latest Nifty 50 constituents, download enough daily OHLCV history for each stock, calculate RSI(14) and MACD(12,26,9), and return only stocks where RSI is above 70 and the MACD line has crossed above the signal line on the latest completed candle. Export the result as a sorted table and CSV with symbol, company name, close, RSI, MACD, signal, crossover date, volume, and notes. Use clean project structure, logging, retry logic, rate limiting, and error handling for NSE session and header requirements.

## Stepwise Copilot Prompts

### Prompt 1: Project scaffold

Create a Python project for scanning bullish Nifty 50 stocks. Use Python 3.12+, pandas, requests, and a technical-indicator library or your own indicator functions. Organize the code into modules for data fetching, indicator calculation, screening, output formatting, and configuration. Add a CLI entry point so the app can be run from the terminal.

### Prompt 2: NSE data fetcher

Implement an NSE data service that fetches the current Nifty 50 constituents from NSE India and then downloads at least 250 daily candles for each stock. Use requests.Session, browser-like headers, retries with backoff, timeouts, and polite throttling because NSE blocks aggressive traffic. Normalize all returned data into a pandas DataFrame with date, open, high, low, close, and volume columns.

### Prompt 3: Indicator engine

Implement RSI(14) and MACD(12,26,9) calculations for each stock. The code must calculate the MACD line, signal line, and histogram, and expose a boolean flag for a bullish MACD crossover on the latest completed candle. Keep the calculation functions testable and independent from the data-fetch layer.

### Prompt 4: Screening logic

Write the screening logic that keeps only stocks meeting all of these conditions: RSI(14) > 70, MACD line > signal line on the latest candle, and MACD line was less than or equal to the signal line on the prior candle. Return a final list sorted by strongest setup using RSI, MACD spread, and volume strength.

### Prompt 5: Additional bullish confirmations

Enhance the screen with optional confirmation filters: current price above 20 DMA, 50 DMA, and 200 DMA; 20 DMA above 50 DMA; 50 DMA above 200 DMA; volume above 20-day average volume; ADX(14) above 25; breakout above the last 20-day high; and relative strength versus Nifty 50 over the last 1 month and 3 months. Make these filters configurable through a settings file or CLI flags.

### Prompt 6: Reporting

Generate terminal output and CSV output for the shortlisted stocks. Include columns for symbol, company name, last close, RSI, MACD line, signal line, histogram, bullish crossover flag, 20 DMA, 50 DMA, 200 DMA, volume versus 20-day average, and comments on why the stock passed the screen.

### Prompt 7: Robustness

Add logging, exception handling, and per-symbol failure isolation so one bad API response does not stop the full scan. Cache downloaded data locally to avoid unnecessary repeated hits to NSE. Add a dry-run mode and a debug mode.

### Prompt 8: Tests

Create unit tests for RSI and MACD calculations, including a fixture that verifies the bullish crossover logic. Add one integration-style test that runs the screen on sample OHLCV data and confirms that only the expected stocks are returned.

### Prompt 9: Flask web dashboard

Build a professional-grade Flask web application on top of the Nifty 50 bullish scanner. The webpage must show the shortlisted stocks in a clean, modern dashboard with a strong information hierarchy, responsive layout, filter controls, sortable table columns, search, indicator badges, and export buttons for CSV download. Use Jinja templates, Flask blueprints where appropriate, structured static assets, and a polished visual design with purposeful typography, clear spacing, strong contrast, subtle gradients or background texture, and lightweight animations for page load and table refresh. Show summary cards for total shortlisted stocks, average RSI, strongest MACD spread, and last scan time. Add a stock detail modal or drill-down page that explains why each stock passed the screen, including RSI, MACD, signal, histogram, moving averages, volume confirmation, and bullish notes. The application should support manual refresh, cached scan results, error banners, and empty states, and it should be production-ready in structure, styling, and user experience.

### Prompt 10: Standalone Flask application prompt

Create a professional Flask web application that lists bullish stocks from the Indian stock exchange using NSE as the source of truth. The application must fetch the latest Nifty 50 constituents from NSE, download enough daily price history for each stock, calculate RSI, MACD, MACD signal, histogram, 50 DMA, and 200 DMA, and identify bullish stocks where RSI is above 70, the MACD line has crossed above the signal line on the latest completed day, current price is above DMA 50 and DMA 200, and DMA 50 is above DMA 200. Build the app with a clean project structure using Flask, Jinja templates, modular services, configuration files, logging, retries, caching, and error handling for NSE requests. Create a polished dashboard page that displays the bullish stocks in a responsive, sortable, searchable table with columns for symbol, company name, last close, RSI, MACD line, signal line, crossover status, DMA 50, DMA 200, volume strength, and scan timestamp. Add summary cards at the top for total bullish stocks, average RSI, strongest MACD spread, and last refresh time. Include filters for RSI threshold, price above moving averages, and manual refresh. Add a stock details page or modal that explains why each stock qualified, with indicator values and bullish notes. Provide CSV export, empty states, loading states, and friendly error messages. Use professional visual design, clear typography, balanced spacing, subtle gradients or layered backgrounds, and lightweight motion so the UI feels like a production dashboard rather than a basic demo. Include the complete Flask application code, templates, CSS, route handlers, service layer, and instructions to run the app locally.

## Other Parameters Worth Checking For A Bullish Pattern

1. Volume breakout: bullish moves are more reliable when current volume is above the 20-day average.
2. Trend alignment: current price above 20 DMA, 50 DMA, and 200 DMA reduces false positives.
3. Moving-average structure: 20 DMA > 50 DMA > 200 DMA confirms a stronger uptrend.
4. ADX strength: ADX above 25 helps confirm that momentum is strong, not sideways noise.
5. Breakout level: a close above the recent swing high or 20-day high confirms price acceptance.
6. Relative strength: compare stock performance against Nifty 50 over 1 month and 3 months.
7. Weekly confirmation: a bullish daily setup that also aligns with the weekly trend is stronger.
8. Delivery or participation trend: rising delivery percentage or sustained broad participation can confirm conviction.

## Screener Query

Use this as the primary draft if your Screener account exposes MACD functions and prior-period references. If index membership is not directly available in Screener, run it inside a Nifty 50 watchlist.

`RSI(14)` means the Relative Strength Index calculated over the last 14 periods. On a daily chart, 14 means the last 14 trading days. If Screener rejects the value in brackets, use plain `RSI`, which follows Screener's default RSI field.

To detect an upward MACD crossover in Screener, use two checks together:

1. Current candle confirmation: `MACD Line(12,26,9) > MACD Signal(12,26,9)`
2. Previous candle confirmation: `MACD Line(12,26,9) previous day <= MACD Signal(12,26,9) previous day`

That combination means the MACD line is above the signal line today, but was at or below it on the previous day, which is the standard bullish crossover condition.

MACD upward crossover Screener query:

```text
RSI > 70
AND MACD Line(12,26,9) > MACD Signal(12,26,9)
AND MACD Line(12,26,9) previous day <= MACD Signal(12,26,9) previous day
AND Current price > DMA 50
AND Current price > DMA 200
AND DMA 50 > DMA 200
```

Fallback Screener query if your Screener setup rejects indicator values in brackets:

```text
RSI > 70
AND MACD Line > MACD Signal
AND MACD Line previous day <= MACD Signal previous day
AND Current price > DMA 50
AND Current price > DMA 200
AND DMA 50 > DMA 200
```

## Note

NSE's live index constituent endpoint was reachable during generation, but the historical-candle endpoint was not stable from this environment. Because RSI and MACD require reliable price history, the file above focuses on the prompt pack and screen definition needed to generate the actual bullish-stock list in a Python application.