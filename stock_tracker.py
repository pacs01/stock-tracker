#!/usr/bin/env python3
"""
Stock Tracker - Track and visualize stock prices over time
"""

import argparse
import sys

from utils import parse_time_period, parse_duration
from data_fetcher import fetch_stock_data
from plotting import plot_stock_data


def main():
    parser = argparse.ArgumentParser(
        description='Track and visualize stock performance over time (normalized to show relative percentage change)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s COKE AAPL MSFT --period 1y
  %(prog)s TSLA --period 6mo
  %(prog)s COKE AAPL --period 2024-01-01:2024-12-31
  %(prog)s GOOGL AMZN --period 3mo
  %(prog)s US0378331005 --period 1y  # Using ISIN
  %(prog)s AAPL IE00B4BNMY34 --period 6mo  # Mix tickers and ISINs
  %(prog)s TSLA RIVN --period 1y --benchmark "^GSPC"  # Compare with S&P 500
  %(prog)s AAPL MSFT --period 6mo --benchmark "^DJI"  # Compare with Dow Jones
  %(prog)s AAPL GOOGL --period 1y --resolution "1mo"  # Monthly resolution with vertical lines
  %(prog)s AAPL GOOGL --period 1y --resolution "1w"  # Weekly resolution for detailed analysis
  %(prog)s AAPL MSFT --period 1y --mark-threshold 5  # Mark 5% increase on all lines

Period formats:
  - Relative: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
  - Date range: YYYY-MM-DD:YYYY-MM-DD

Resolution formats:
  - Single duration: 1d, 1w, 1mo, etc.
  - Defines interval for vertical lines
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

    parser.add_argument(
        '-b', '--benchmark',
        help='Benchmark ticker symbol or ISIN to compare against (displayed as grey dashed line)'
    )

    parser.add_argument(
        '-r', '--resolution',
        help='Single duration for grid intervals (e.g., "1w", "1mo") - defines vertical lines on the charts'
    )

    parser.add_argument(
        '-m', '--mark-threshold',
        type=float,
        help='Mark the point where each line reaches this percentage increase (e.g., 5 for 5%)'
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
            title = f"Stock Performance: {tickers_str} ({start_date.date()} to {end_date.date()})"
        else:
            title = f"Stock Performance: {tickers_str} ({period_type})"

    print(f"Fetching stock data for: {', '.join(args.tickers)}")
    if args.benchmark:
        print(f"Benchmark: {args.benchmark}")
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

    # Fetch benchmark data if specified
    benchmark_data = None
    if args.benchmark:
        benchmark_result = fetch_stock_data(
            [args.benchmark],
            start_date=start_date,
            end_date=end_date,
            period=period_type if period_type != 'custom' else '1d'
        )
        if benchmark_result:
            # Get the first (and only) item from the dictionary
            benchmark_ticker = list(benchmark_result.keys())[0]
            benchmark_df = benchmark_result[benchmark_ticker]
            benchmark_data = (benchmark_ticker, benchmark_df)
        else:
            print(f"Warning: Could not fetch benchmark data for {args.benchmark}", file=sys.stderr)

    # Parse resolution if specified
    resolution_dates = None
    resolution_labels = None
    if args.resolution:
        try:
            # Get the start date from the first stock's data
            first_stock_df = list(stock_data.values())[0]
            data_start_date = first_stock_df.index[0]
            data_end_date = first_stock_df.index[-1]

            # Parse resolution duration
            resolution_duration = parse_duration(args.resolution)
            resolution_dates = []
            resolution_labels = []

            # Generate dates from start to end with resolution intervals
            current_date = data_start_date
            period_num = 0
            while current_date <= data_end_date:
                resolution_dates.append(current_date)
                resolution_labels.append(f"{args.resolution}×{period_num}")
                current_date = current_date + resolution_duration
                period_num += 1

            # Add end date if not already included
            if resolution_dates[-1] < data_end_date:
                resolution_dates.append(data_end_date)
                resolution_labels.append(f"{args.resolution}×{period_num}")

            print(f"Resolution: {args.resolution} ({len(resolution_dates)-1} periods)")

        except ValueError as e:
            print(f"Error parsing resolution: {e}", file=sys.stderr)
            resolution_dates = None
            resolution_labels = None

    # Plot the data
    plot_stock_data(stock_data, title=title, benchmark_data=benchmark_data,
                   resolution_dates=resolution_dates, resolution_labels=resolution_labels,
                   mark_threshold=args.mark_threshold)


if __name__ == '__main__':
    main()
