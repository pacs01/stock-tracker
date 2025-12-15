# Stock Tracker

A Python script to track and visualize stock performance over customizable time periods.

## Features

- Fetch real-time and historical stock data
- Normalized performance chart: all stocks start at 0% for easy comparison
- Compare stocks with different price levels side-by-side
- Support for multiple stocks on a single chart
- Accept both ticker symbols and ISIN codes (can be mixed)
- Works with stocks, ETFs, and other securities
- Optional benchmark comparison (displayed in grey as dashed line)
- **Combined Index chart**: when using a benchmark, see how all your stocks perform together as an equal-weighted index vs the benchmark
- **Threshold markers**: mark the point where each line reaches a specific percentage increase on all charts
- **Hover tooltips**: interactive tooltips showing all values at cursor position, sorted by percentage descending
- Resolution-based analysis: define time intervals with vertical lines on charts
- Trading volume graph: visualize normalized daily trading volume changes
- Flexible time period options (relative periods or custom date ranges)
- Interactive matplotlib charts with toolbar
- Display percentage change for each stock over the selected period
- Color-coded performance: green for gains, red for losses in legend
- Legend sorted by performance (percentage change descending)
- Scrollable window for large charts

## Installation

1. Create a virtual environment:

```bash
python3 -m venv venv
```

2. Activate the virtual environment:

```bash
source venv/bin/activate
```

3. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Basic syntax:

```bash
python stock_tracker.py TICKER1 TICKER2 ... [options]
```

### Examples

Track Coca-Cola Consolidated over the past year:
```bash
python stock_tracker.py COKE --period 1y
```

Compare multiple stocks over 6 months:
```bash
python stock_tracker.py COKE AAPL MSFT --period 6mo
```

Use a custom date range:
```bash
python stock_tracker.py TSLA --period 2024-01-01:2024-12-31
```

Track multiple stocks with a custom title:
```bash
python stock_tracker.py GOOGL AMZN --period 3mo --title "Tech Giants Q4 2024"
```

Use ISIN codes (works for stocks and ETFs):
```bash
python stock_tracker.py US0378331005 --period 1y
```

Mix tickers and ISINs:
```bash
python stock_tracker.py AAPL IE00B4BNMY34 --period 6mo
```

Compare stocks against a benchmark (note: quote the `^` character):
```bash
python stock_tracker.py TSLA RIVN --period 1y --benchmark "^GSPC"
```

Use ISIN as benchmark:
```bash
python stock_tracker.py AAPL MSFT --period 6mo --benchmark IE00B4BNMY34
```

Use monthly resolution with vertical lines:
```bash
python stock_tracker.py AAPL GOOGL --period 1y --resolution "1mo"
```

Use weekly resolution for detailed analysis:
```bash
python stock_tracker.py AAPL GOOGL --period 1y --resolution "1w"
```

Compare multiple stocks against a benchmark (shows Combined Index chart):
```bash
python stock_tracker.py AAPL MSFT META COKE --period 2mo --benchmark "^GSPC"
```

Mark 5% threshold on all lines:
```bash
python stock_tracker.py AAPL MSFT --period 1y --mark-threshold 5
```

Combine threshold markers with benchmark:
```bash
python stock_tracker.py TSLA RIVN --period 1y --benchmark "^GSPC" --mark-threshold 10
```

### Command Line Options

- `tickers`: One or more stock ticker symbols or ISINs (required) - can be mixed
- `-p, --period`: Time period for the chart (default: 1mo)
- `-t, --title`: Custom chart title (optional)
- `-b, --benchmark`: Benchmark ticker or ISIN to compare against (optional)
- `-r, --resolution`: Single duration for grid intervals (e.g., "1w", "1mo") - defines vertical lines on the charts (optional)
- `-m, --mark-threshold`: Mark the point where each line reaches this percentage increase (e.g., 5 for 5%) (optional)

### Supported Time Periods

**Relative periods:**
- `1d` - 1 day
- `5d` - 5 days
- `1mo` - 1 month
- `3mo` - 3 months
- `6mo` - 6 months
- `1y` - 1 year
- `2y` - 2 years
- `5y` - 5 years
- `10y` - 10 years
- `ytd` - Year to date
- `max` - Maximum available history

**Custom date range:**
- `YYYY-MM-DD:YYYY-MM-DD` (e.g., `2024-01-01:2024-12-31`)

## Popular Stock Tickers

- COKE - Coca-Cola Consolidated, Inc.
- AAPL - Apple Inc.
- MSFT - Microsoft Corporation
- GOOGL - Alphabet Inc.
- AMZN - Amazon.com, Inc.
- TSLA - Tesla, Inc.
- META - Meta Platforms, Inc.
- NVDA - NVIDIA Corporation

## Popular Benchmark Tickers

- ^GSPC - S&P 500 Index
- ^DJI - Dow Jones Industrial Average
- ^IXIC - NASDAQ Composite
- ^RUT - Russell 2000 Index
- ^FTSE - FTSE 100 Index
- ^GDAXI - DAX Index (Germany)
- ^N225 - Nikkei 225 (Japan)

## Requirements

- Python 3.7+
- yfinance
- matplotlib
- pandas
- PyQt5 (for scrollable window)

## Notes

### General
- Stock data is fetched from Yahoo Finance via the yfinance library
- The chart displays normalized performance: all stocks start at 0% and show relative percentage change over time
- This normalization makes it easy to compare performance of stocks with vastly different price levels
- Charts are interactive with matplotlib toolbar (zoom/pan)
- Scrollable window automatically appears when content is large
- Percentage change is displayed in the legend and printed to the console
- Legend is automatically sorted by performance (best to worst)
- Percentage values are color-coded: **green** for positive gains, **red** for negative losses in legend

### Chart Layout
**Without benchmark:**
- Stock Performance graph (individual stocks)
- Trading Volume graph (all stocks)

**With benchmark:**
- Stock Performance graph (individual stocks + benchmark)
- **Combined Index vs Benchmark** graph (equal-weighted average of all your stocks vs benchmark)
- Trading Volume graph (all stocks)

### Combined Index Chart
- The Combined Index chart only appears when you use the `--benchmark` option
- Calculates an equal-weighted average of all non-benchmark stocks
- Treats your stocks as if they were a single index/portfolio
- Shows how your combined portfolio performs against the benchmark
- Blue line = Combined Index, Grey dashed line = Benchmark
- Both normalized to start at 0% for easy comparison
- Useful to see if your overall stock selection beats the benchmark

### ISIN Support
- You can use 12-character ISIN codes (e.g., US0378331005 for Apple)
- ISINs work for stocks, ETFs, and other securities available on Yahoo Finance
- You can mix ticker symbols and ISINs in the same command

### Benchmark
- Use `--benchmark` to compare stocks against an index (e.g., ^GSPC for S&P 500, ^DJI for Dow Jones)
- **Important**: When using benchmark tickers with `^`, you must quote them: `--benchmark "^GSPC"` (the `^` is a special shell character)
- Benchmarks are displayed as grey dashed lines in the charts

### Resolution
- Resolution: Use `--resolution` to set time intervals for visual markers (e.g., "1w" for weekly, "1mo" for monthly)
- Resolution format: Use durations like "1d", "1w", "1mo" (days: 1d, weeks: 1w, months: 1mo, years: 1y)
- When resolution is used, red dotted vertical lines mark each period boundary on all charts (except start and end)
- Helps visualize performance changes at regular intervals throughout the time period

### Threshold Markers
- Use `--mark-threshold` to mark the point where each line reaches a specific percentage increase
- Example: `--mark-threshold 5` marks the first point where each stock reaches a 5% gain
- Visual indicators on the first two charts:
  - A red dashed horizontal line at the threshold level (e.g., at y=5%), shown in legend as "Threshold (5%)"
  - Colored markers on each line at the point where it crosses the threshold
  - Stock Performance chart: marks each stock and the benchmark
  - Combined Index chart: marks the combined index and the benchmark
- Markers are color-matched to their respective lines for easy identification
- Useful for comparing how quickly different stocks reach specific performance milestones
- If a line never reaches the threshold, no marker is shown for that line (but the horizontal line still appears)

### Trading Volume
- Trading volume graph shows normalized daily volume changes starting at 0% for easy comparison across stocks
- Volume data is fetched from Yahoo Finance along with price data

### Hover Tooltips
- Interactive tooltips appear when hovering over any of the three charts
- Shows all values at the cursor's x-position (date), sorted by percentage descending
- Displays:
  - Date at cursor position
  - All ticker symbols with their percentage values at that date
  - Values sorted from highest to lowest
- Automatically appears/disappears as you move the mouse
- Tooltip follows your cursor vertically for easy reading

### Other
- Data availability depends on the stock and time period selected
