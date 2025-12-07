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
- Milestone markers: mark specific points in time with vertical lines
- Performance table: view percentage changes and trading volume at start, milestones, and end
- Flexible time period options (relative periods or custom date ranges)
- Interactive matplotlib charts
- Display percentage change for each stock over the selected period
- Color-coded performance: green for gains, red for losses (in legend and table)
- Legend sorted by performance (percentage change descending)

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

Mark specific milestones with vertical lines and performance table:
```bash
python stock_tracker.py AAPL GOOGL --period 1y --milestones "3mo,6mo,9mo"
```

### Command Line Options

- `tickers`: One or more stock ticker symbols or ISINs (required) - can be mixed
- `-p, --period`: Time period for the chart (default: 1mo)
- `-t, --title`: Custom chart title (optional)
- `-b, --benchmark`: Benchmark ticker or ISIN to compare against (optional)
- `-m, --milestones`: Comma-separated list of durations to mark (e.g., "1mo,3mo,6mo") (optional)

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

## Notes

- Stock data is fetched from Yahoo Finance via the yfinance library
- The chart displays normalized performance: all stocks start at 0% and show relative percentage change over time
- This normalization makes it easy to compare performance of stocks with vastly different price levels
- Charts are interactive and can be zoomed/panned
- Percentage change is displayed in the legend and printed to the console
- Legend is automatically sorted by performance (best to worst)
- Percentage values are color-coded: **green** for positive gains, **red** for negative losses (both in legend and milestone table)
- ISIN support: You can use 12-character ISIN codes (e.g., US0378331005 for Apple)
- ISINs work for stocks, ETFs, and other securities available on Yahoo Finance
- You can mix ticker symbols and ISINs in the same command
- Benchmark: Use `--benchmark` to compare stocks against an index (e.g., ^GSPC for S&P 500, ^DJI for Dow Jones)
- **Important**: When using benchmark tickers with `^`, you must quote them: `--benchmark "^GSPC"` (the `^` is a special shell character)
- Benchmarks are displayed as grey dashed lines in the chart
- Milestones: Use `--milestones` to mark specific durations with red dotted vertical lines
- Milestone format: Use durations like "1mo,3mo,6mo" (days: 1d, weeks: 1w, months: 1mo, years: 1y)
- When milestones are used, a performance table appears below the chart showing percentage changes and trading volume at start, each milestone, and end
- Table structure: each stock has two rows (percentage change row + volume row) with the ticker cell spanning both
- Volume is displayed in abbreviated format (K for thousands, M for millions, B for billions) in italic gray text
- Data availability depends on the stock and time period selected
