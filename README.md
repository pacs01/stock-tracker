# Stock Tracker

A Python script to track and visualize stock prices over customizable time periods.

## Features

- Fetch real-time and historical stock data
- Support for multiple stocks on a single chart
- Accept both ticker symbols and ISIN codes (can be mixed)
- Works with stocks, ETFs, and other securities
- Flexible time period options (relative periods or custom date ranges)
- Interactive matplotlib charts
- Display percentage change for each stock over the selected period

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

### Command Line Options

- `tickers`: One or more stock ticker symbols or ISINs (required) - can be mixed
- `-p, --period`: Time period for the chart (default: 1mo)
- `-t, --title`: Custom chart title (optional)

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

## Requirements

- Python 3.7+
- yfinance
- matplotlib
- pandas

## Notes

- Stock data is fetched from Yahoo Finance via the yfinance library
- The script displays closing prices by default
- Charts are interactive and can be zoomed/panned
- Percentage change is displayed in the legend and printed to the console
- ISIN support: You can use 12-character ISIN codes (e.g., US0378331005 for Apple)
- ISINs work for stocks, ETFs, and other securities available on Yahoo Finance
- You can mix ticker symbols and ISINs in the same command
- Data availability depends on the stock and time period selected
