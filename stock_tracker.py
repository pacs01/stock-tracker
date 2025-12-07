#!/usr/bin/env python3
"""
Stock Tracker - Track and visualize stock prices over time
"""

import argparse
import sys
from datetime import datetime, timedelta
import yfinance as yf
import matplotlib.pyplot as plt
import pandas as pd


def parse_time_period(period_str):
    """
    Parse time period string and return start and end dates.

    Supports:
    - Relative periods: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
    - Date ranges: YYYY-MM-DD:YYYY-MM-DD

    Returns:
        tuple: (start_date, end_date, period_type)
    """
    period_str = period_str.lower().strip()

    # Check if it's a date range
    if ':' in period_str:
        try:
            start_str, end_str = period_str.split(':')
            start_date = datetime.strptime(start_str.strip(), '%Y-%m-%d')
            end_date = datetime.strptime(end_str.strip(), '%Y-%m-%d')
            return start_date, end_date, 'custom'
        except ValueError:
            raise ValueError(f"Invalid date range format. Use YYYY-MM-DD:YYYY-MM-DD")

    # Handle predefined periods
    predefined_periods = ['1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max']
    if period_str in predefined_periods:
        return None, None, period_str

    raise ValueError(f"Invalid period '{period_str}'. Use formats like: 1d, 1mo, 1y, or YYYY-MM-DD:YYYY-MM-DD")


def is_isin(identifier):
    """
    Check if the identifier looks like an ISIN.
    ISIN format: 2 letter country code + 9 alphanumeric + 1 check digit = 12 chars

    Args:
        identifier: String to check

    Returns:
        bool: True if it looks like an ISIN
    """
    if len(identifier) != 12:
        return False

    # First two characters should be letters (country code)
    if not identifier[:2].isalpha():
        return False

    # Rest should be alphanumeric
    if not identifier[2:].isalnum():
        return False

    return True


def resolve_identifier(identifier):
    """
    Resolve an identifier (ticker or ISIN) to a ticker symbol.

    Args:
        identifier: Stock ticker or ISIN

    Returns:
        tuple: (resolved_ticker, display_name)
    """
    # Check if it's an ISIN
    if is_isin(identifier):
        # Try to use ISIN directly - yfinance may support it in some markets
        # For some exchanges, we need to add suffix (e.g., .SW for Switzerland)
        # First, try the ISIN as-is
        try:
            test_stock = yf.Ticker(identifier)
            # Try to fetch minimal data to validate
            info = test_stock.info
            if info and 'symbol' in info:
                actual_ticker = info.get('symbol', identifier)
                print(f"Resolved ISIN {identifier} to {actual_ticker}")
                return actual_ticker, actual_ticker
        except:
            pass

        # If direct ISIN doesn't work, try to search for it
        try:
            # Search by ISIN using yfinance search (not always available)
            # For now, we'll just try the ISIN directly with yfinance
            print(f"Using ISIN {identifier} directly")
            return identifier, identifier
        except:
            pass

    # Not an ISIN or resolution failed - use as-is (ticker)
    return identifier, identifier


def fetch_stock_data(identifiers, start_date=None, end_date=None, period='1mo'):
    """
    Fetch stock data for given tickers or ISINs and time period.

    Args:
        identifiers: List of stock ticker symbols or ISINs
        start_date: Start date for custom range
        end_date: End date for custom range
        period: Predefined period string

    Returns:
        dict: Dictionary mapping ticker to DataFrame of stock data
    """
    stock_data = {}

    for identifier in identifiers:
        try:
            # Resolve identifier (could be ticker or ISIN)
            resolved_ticker, display_name = resolve_identifier(identifier)

            stock = yf.Ticker(resolved_ticker)

            if start_date and end_date:
                df = stock.history(start=start_date, end=end_date)
            else:
                df = stock.history(period=period)

            if df.empty:
                print(f"Warning: No data found for {identifier}", file=sys.stderr)
                continue

            # Use display name for storage
            stock_data[display_name] = df
            print(f"Fetched {len(df)} data points for {identifier}")

        except Exception as e:
            print(f"Error fetching data for {identifier}: {e}", file=sys.stderr)

    return stock_data


def plot_stock_data(stock_data, title="Stock Prices"):
    """
    Create a chart with stock prices over time.

    Args:
        stock_data: Dictionary mapping ticker to DataFrame
        title: Chart title
    """
    if not stock_data:
        print("No stock data to plot", file=sys.stderr)
        return

    plt.figure(figsize=(12, 6))

    for ticker, df in stock_data.items():
        # Calculate percentage change
        start_price = df['Close'].iloc[0]
        end_price = df['Close'].iloc[-1]
        pct_change = ((end_price - start_price) / start_price) * 100

        # Format label with percentage change
        sign = '+' if pct_change >= 0 else ''
        label = f"{ticker} ({sign}{pct_change:.2f}%)"

        plt.plot(df.index, df['Close'], label=label, linewidth=2)

        # Print percentage change to console
        print(f"{ticker}: {sign}{pct_change:.2f}% (${start_price:.2f} → ${end_price:.2f})")

    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Price (USD)', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.show()


def main():
    parser = argparse.ArgumentParser(
        description='Track and visualize stock prices over time',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s COKE AAPL MSFT --period 1y
  %(prog)s TSLA --period 6mo
  %(prog)s COKE AAPL --period 2024-01-01:2024-12-31
  %(prog)s GOOGL AMZN --period 3mo
  %(prog)s US0378331005 --period 1y  # Using ISIN
  %(prog)s AAPL IE00B4BNMY34 --period 6mo  # Mix tickers and ISINs

Period formats:
  - Relative: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
  - Date range: YYYY-MM-DD:YYYY-MM-DD
        """
    )

    parser.add_argument(
        'tickers',
        nargs='+',
        help='Stock ticker symbols or ISINs (e.g., AAPL, US0378331005) - can be mixed'
    )

    parser.add_argument(
        '-p', '--period',
        default='1mo',
        help='Time period (default: 1mo)'
    )

    parser.add_argument(
        '-t', '--title',
        help='Custom chart title'
    )

    args = parser.parse_args()

    # Parse time period
    try:
        start_date, end_date, period_type = parse_time_period(args.period)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    # Generate title
    if args.title:
        title = args.title
    else:
        tickers_str = ', '.join(args.tickers)
        if period_type == 'custom':
            title = f"Stock Prices: {tickers_str} ({start_date.date()} to {end_date.date()})"
        else:
            title = f"Stock Prices: {tickers_str} ({period_type})"

    print(f"Fetching stock data for: {', '.join(args.tickers)}")
    print(f"Period: {args.period}\n")

    # Fetch stock data
    stock_data = fetch_stock_data(
        args.tickers,
        start_date=start_date,
        end_date=end_date,
        period=period_type if period_type != 'custom' else '1d'
    )

    if not stock_data:
        print("No stock data available to plot", file=sys.stderr)
        sys.exit(1)

    # Plot the data
    plot_stock_data(stock_data, title=title)


if __name__ == '__main__':
    main()
