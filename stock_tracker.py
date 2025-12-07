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
import numpy as np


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


def parse_duration(duration_str):
    """
    Parse a duration string and return a timedelta.

    Supports:
    - Days: 1d, 5d, 10d
    - Weeks: 1w, 2w, 4w
    - Months (approximate): 1mo, 3mo, 6mo (assumes 30 days per month)
    - Years (approximate): 1y, 2y (assumes 365 days per year)

    Args:
        duration_str: Duration string (e.g., "1mo", "3mo", "6mo")

    Returns:
        timedelta: Corresponding time delta
    """
    duration_str = duration_str.lower().strip()

    # Parse days
    if duration_str.endswith('d'):
        try:
            days = int(duration_str[:-1])
            return timedelta(days=days)
        except ValueError:
            raise ValueError(f"Invalid duration: {duration_str}")

    # Parse weeks
    if duration_str.endswith('w'):
        try:
            weeks = int(duration_str[:-1])
            return timedelta(weeks=weeks)
        except ValueError:
            raise ValueError(f"Invalid duration: {duration_str}")

    # Parse months (approximate)
    if duration_str.endswith('mo'):
        try:
            months = int(duration_str[:-2])
            return timedelta(days=months * 30)
        except ValueError:
            raise ValueError(f"Invalid duration: {duration_str}")

    # Parse years (approximate)
    if duration_str.endswith('y'):
        try:
            years = int(duration_str[:-1])
            return timedelta(days=years * 365)
        except ValueError:
            raise ValueError(f"Invalid duration: {duration_str}")

    raise ValueError(f"Invalid duration '{duration_str}'. Use formats like: 1d, 1w, 1mo, 1y")


def format_volume(volume):
    """
    Format volume with K, M, B abbreviations.

    Args:
        volume: Volume number

    Returns:
        str: Formatted volume string
    """
    if volume >= 1_000_000_000:
        return f"{volume / 1_000_000_000:.1f}B"
    elif volume >= 1_000_000:
        return f"{volume / 1_000_000:.1f}M"
    elif volume >= 1_000:
        return f"{volume / 1_000:.1f}K"
    else:
        return f"{int(volume)}"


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


def plot_stock_data(stock_data, title="Stock Performance", benchmark_data=None, milestone_dates=None, milestone_labels=None):
    """
    Create a chart with normalized stock performance over time.
    All stocks start at 0% and show relative percentage change.

    Args:
        stock_data: Dictionary mapping ticker to DataFrame
        title: Chart title
        benchmark_data: Optional tuple of (benchmark_ticker, benchmark_df)
        milestone_dates: Optional list of dates to mark with vertical lines
        milestone_labels: Optional list of labels for the milestones
    """
    if not stock_data:
        print("No stock data to plot", file=sys.stderr)
        return

    # Adjust figure size if we need space for a table
    if milestone_dates:
        fig, (ax, table_ax) = plt.subplots(2, 1, figsize=(12, 8),
                                            gridspec_kw={'height_ratios': [3, 1]})
        table_ax.axis('off')
    else:
        fig, ax = plt.subplots(figsize=(12, 6))

    # Make the main chart background transparent for heatmap
    ax.patch.set_alpha(0)

    # Calculate percentage changes for all items
    items_with_pct = []

    for ticker, df in stock_data.items():
        start_price = df['Close'].iloc[0]
        end_price = df['Close'].iloc[-1]
        pct_change = ((end_price - start_price) / start_price) * 100
        items_with_pct.append({
            'ticker': ticker,
            'df': df,
            'pct_change': pct_change,
            'start_price': start_price,
            'end_price': end_price,
            'is_benchmark': False
        })

    # Add benchmark if provided
    if benchmark_data:
        benchmark_ticker, benchmark_df = benchmark_data
        start_price = benchmark_df['Close'].iloc[0]
        end_price = benchmark_df['Close'].iloc[-1]
        pct_change = ((end_price - start_price) / start_price) * 100
        items_with_pct.append({
            'ticker': benchmark_ticker,
            'df': benchmark_df,
            'pct_change': pct_change,
            'start_price': start_price,
            'end_price': end_price,
            'is_benchmark': True
        })

    # Sort by percentage change descending
    items_with_pct.sort(key=lambda x: x['pct_change'], reverse=True)

    # Store line objects for highlighting
    line_objects = {}

    # Plot all items with normalized data
    for item in items_with_pct:
        ticker = item['ticker']
        df = item['df']
        pct_change = item['pct_change']
        start_price = item['start_price']
        end_price = item['end_price']
        is_benchmark = item['is_benchmark']

        # Normalize data: calculate percentage change from starting price for each data point
        normalized_data = ((df['Close'] - start_price) / start_price) * 100

        # Format label with percentage change
        sign = '+' if pct_change >= 0 else ''
        label = f"{ticker} ({sign}{pct_change:.2f}%)"

        # Plot with grey color for benchmark, default colors for others
        if is_benchmark:
            line, = ax.plot(df.index, normalized_data, label=label, linewidth=2, color='grey', linestyle='--', alpha=0.7, zorder=2)
            print(f"*{ticker} (benchmark): {sign}{pct_change:.2f}% (${start_price:.2f} → ${end_price:.2f})")
        else:
            line, = ax.plot(df.index, normalized_data, label=label, linewidth=2, zorder=2)
            print(f"{ticker}: {sign}{pct_change:.2f}% (${start_price:.2f} → ${end_price:.2f})")

        # Store line object and original properties for highlighting
        line_objects[ticker] = {
            'line': line,
            'original_linewidth': line.get_linewidth(),
            'original_alpha': line.get_alpha() if line.get_alpha() is not None else 1.0
        }

    # Draw heatmap if milestones are provided (after plotting lines to get correct y-axis)
    if milestone_dates:
        from matplotlib.patches import Rectangle
        from matplotlib.colors import Normalize

        # Collect all milestone dates including start and end
        all_milestone_dates = [items_with_pct[0]['df'].index[0]] + milestone_dates + [items_with_pct[0]['df'].index[-1]]

        # Create labels for all milestone dates
        all_milestone_labels = ['Start'] + (milestone_labels if milestone_labels else [f'M{i+1}' for i in range(len(milestone_dates))]) + ['End']

        # Collect volume data for heatmap (sum between milestones)
        volume_matrix = []  # Sum of volumes between milestones
        volume_pct_matrix = []  # Percentage changes
        max_volume_pct = 0
        for item in items_with_pct:
            df = item['df']
            volumes = []
            volume_pcts = []
            previous_volume = None

            # Calculate sum of volumes between consecutive milestone dates
            for i in range(len(all_milestone_dates)):
                if i == 0:
                    # First milestone (Start) - no period before it
                    volumes.append(0)
                    volume_pcts.append(None)
                else:
                    # Sum volumes from previous milestone to current milestone
                    start_date = all_milestone_dates[i-1]
                    end_date = all_milestone_dates[i]

                    try:
                        # Filter dataframe for the period between milestones
                        mask = (df.index >= start_date) & (df.index <= end_date)
                        period_df = df.loc[mask]

                        if 'Volume' in period_df.columns and len(period_df) > 0:
                            volume_sum = period_df['Volume'].sum()
                            if pd.notna(volume_sum) and volume_sum > 0:
                                volumes.append(volume_sum)

                                # Calculate percentage change from previous period
                                if previous_volume is not None and previous_volume > 0:
                                    vol_pct_change = ((volume_sum - previous_volume) / previous_volume) * 100
                                    volume_pcts.append(vol_pct_change)
                                    max_volume_pct = max(max_volume_pct, abs(vol_pct_change))
                                else:
                                    volume_pcts.append(None)

                                previous_volume = volume_sum
                            else:
                                volumes.append(0)
                                volume_pcts.append(None)
                        else:
                            volumes.append(0)
                            volume_pcts.append(None)
                    except:
                        volumes.append(0)
                        volume_pcts.append(None)

            volume_matrix.append(volumes)
            volume_pct_matrix.append(volume_pcts)

        # Normalize volume percentage changes for color mapping
        if max_volume_pct > 0:
            volume_pct_array = np.array(volume_pct_matrix)
            # Use symmetric range around 0 for diverging colormap
            norm = Normalize(vmin=-max_volume_pct, vmax=max_volume_pct)
            cmap = plt.cm.RdYlGn  # Red for negative, Yellow for neutral, Green for positive

            # Get actual y-axis limits from the plotted data
            y_min, y_max = ax.get_ylim()

            # Calculate the height per stock
            num_stocks = len(items_with_pct)

            # Store rectangle information for hover detection
            heatmap_rects = []

            # Draw rectangles for each stock and milestone period
            # Skip the first period (index 0) and start from index 1
            for stock_idx in range(num_stocks):
                item = items_with_pct[stock_idx]
                df = item['df']
                start_price = item['start_price']

                for period_idx in range(1, len(all_milestone_dates)):
                    # Get volume data for this stock at this period
                    volume = volume_matrix[stock_idx][period_idx]
                    volume_pct_change = volume_pct_matrix[stock_idx][period_idx]

                    # Calculate performance percentage at this milestone
                    milestone_date = all_milestone_dates[period_idx]
                    try:
                        idx = df.index.get_indexer([milestone_date], method='nearest')[0]
                        if idx >= 0 and idx < len(df):
                            price_at_milestone = df['Close'].iloc[idx]
                            pct_at_milestone = ((price_at_milestone - start_price) / start_price) * 100
                        else:
                            pct_at_milestone = None
                    except:
                        pct_at_milestone = None

                    # Get color based on volume percentage change
                    if volume_pct_change is not None:
                        color = cmap(norm(volume_pct_change))
                    else:
                        # Default to neutral color if no percentage available
                        color = cmap(norm(0))

                    # Calculate rectangle position
                    # Rectangle spans from previous milestone to current one
                    x_start = all_milestone_dates[period_idx - 1]
                    x_width = all_milestone_dates[period_idx] - all_milestone_dates[period_idx - 1]

                    # Y position - reverse order to match legend (top to bottom)
                    # Legend shows items from top to bottom (best performer first)
                    # So stock_idx=0 should be at the top (y_max)
                    y_height = (y_max - y_min) / num_stocks
                    y_position = y_max - ((stock_idx + 1) * y_height)

                    # Draw rectangle
                    rect = Rectangle((x_start, y_position), x_width, y_height,
                                   facecolor=color, alpha=0.3, zorder=0, edgecolor='none')
                    ax.add_patch(rect)

                    # Store rectangle info for hover
                    heatmap_rects.append({
                        'rect': rect,
                        'x_start': x_start,
                        'x_end': x_start + x_width,
                        'y_start': y_position,
                        'y_end': y_position + y_height,
                        'volume': volume,
                        'volume_pct': volume_pct_change,
                        'ticker': items_with_pct[stock_idx]['ticker'],
                        'milestone_label': all_milestone_labels[period_idx],
                        'performance_pct': pct_at_milestone
                    })

            # Restore the y-axis limits to prevent autoscaling
            ax.set_ylim(y_min, y_max)

            # Add colorbar legend for heatmap
            from matplotlib.cm import ScalarMappable
            sm = ScalarMappable(cmap=cmap, norm=norm)
            sm.set_array([])
            cbar = plt.colorbar(sm, ax=ax, orientation='vertical', pad=0.02, aspect=30, shrink=0.8)
            cbar.set_label('Volume Change (%)', rotation=270, labelpad=20, fontsize=10)

            # Add hover annotation - use separate text elements for multi-color support
            # Create text annotations for each line (so we can color them separately)
            annot_line1 = ax.text(0, 0, "", fontsize=9, weight='bold',
                                 ha='left', va='top', zorder=11, visible=False,
                                 bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                                          edgecolor='none', alpha=0.9))
            annot_line2 = ax.text(0, 0, "", fontsize=9,
                                 ha='left', va='top', zorder=11, visible=False,
                                 bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                                          edgecolor='none', alpha=0.9))
            annot_line3 = ax.text(0, 0, "", fontsize=9,
                                 ha='left', va='top', zorder=11, visible=False,
                                 bbox=dict(boxstyle='round,pad=0.5', facecolor='white',
                                          edgecolor='none', alpha=0.9))

            # Create highlight rectangle for heatmap row
            highlight_rect = Rectangle((0, 0), 1, 1, facecolor='white', alpha=0.15,
                                      edgecolor='black', linewidth=2, zorder=1, visible=False)
            ax.add_patch(highlight_rect)

            # Track current highlighted ticker
            current_highlighted_ticker = [None]  # Use list to allow modification in nested function

            # Table cell references (will be populated when table is created)
            table_cells_by_ticker = {}
            table_obj = [None]  # Use list to store table reference

            # Mouse hover event handler
            def on_hover(event):
                if event.inaxes == ax and event.xdata is not None and event.ydata is not None:
                    # Check if mouse is over any heatmap rectangle
                    from matplotlib.dates import date2num

                    # Convert mouse position to matplotlib date number
                    x_mouse = event.xdata
                    y_mouse = event.ydata

                    for rect_info in heatmap_rects:
                        # Convert datetime objects to matplotlib date numbers
                        x_start_num = date2num(rect_info['x_start'])
                        x_end_num = date2num(rect_info['x_end'])

                        if (x_start_num <= x_mouse <= x_end_num and
                            rect_info['y_start'] <= y_mouse <= rect_info['y_end']):
                            # Mouse is over this rectangle
                            ticker = rect_info['ticker']

                            # Highlight the heatmap row and graph line
                            if current_highlighted_ticker[0] != ticker:
                                # Reset previous highlighting
                                if current_highlighted_ticker[0] is not None:
                                    prev_ticker = current_highlighted_ticker[0]

                                    # Reset previous line highlighting
                                    if prev_ticker in line_objects:
                                        prev_line = line_objects[prev_ticker]['line']
                                        prev_line.set_linewidth(line_objects[prev_ticker]['original_linewidth'])
                                        prev_line.set_alpha(line_objects[prev_ticker]['original_alpha'])

                                    # Reset previous table row highlighting
                                    if prev_ticker in table_cells_by_ticker and table_obj[0] is not None:
                                        table = table_obj[0]
                                        prev_ticker_info = table_cells_by_ticker[prev_ticker]
                                        for cell_idx, (row, col) in enumerate(prev_ticker_info['cells']):
                                            original_color = prev_ticker_info['original_colors'][cell_idx]
                                            table[(row, col)].set_facecolor(original_color)

                                # Get the y-range for this stock's row
                                xlim = ax.get_xlim()
                                full_x_width = xlim[1] - xlim[0]

                                # Position and size the highlight rectangle
                                highlight_rect.set_bounds(xlim[0], rect_info['y_start'],
                                                        full_x_width, rect_info['y_end'] - rect_info['y_start'])
                                highlight_rect.set_visible(True)

                                # Highlight the corresponding line
                                if ticker in line_objects:
                                    line = line_objects[ticker]['line']
                                    line.set_linewidth(4)  # Make line thicker
                                    line.set_alpha(1.0)  # Make line fully opaque
                                    line.set_zorder(5)  # Bring to front

                                # Highlight the corresponding table rows
                                if ticker in table_cells_by_ticker and table_obj[0] is not None:
                                    table = table_obj[0]
                                    ticker_info = table_cells_by_ticker[ticker]
                                    for cell_idx, (row, col) in enumerate(ticker_info['cells']):
                                        table[(row, col)].set_facecolor('#ffffcc')  # Light yellow highlight

                                current_highlighted_ticker[0] = ticker
                            # Format volume with percentage change (like in the table)
                            volume = rect_info['volume']
                            volume_pct = rect_info['volume_pct']

                            volume_str = format_volume(volume)
                            if volume_pct is not None:
                                vol_sign = '+' if volume_pct >= 0 else ''
                                volume_str = f"{volume_str} ({vol_sign}{volume_pct:.2f}%)"
                                # Color based on volume percentage change (matching heatmap)
                                volume_color = 'green' if volume_pct >= 0 else 'red'
                            else:
                                # First milestone has no previous, show just absolute value in black
                                volume_color = 'black'

                            # Format performance percentage and determine color
                            perf_pct = rect_info['performance_pct']
                            if perf_pct is not None:
                                sign = '+' if perf_pct >= 0 else ''
                                perf_str = f"{sign}{perf_pct:.2f}%"
                                perf_color = 'green' if perf_pct >= 0 else 'red'
                            else:
                                perf_str = "N/A"
                                perf_color = 'black'

                            # Use data coordinates with offset
                            # Calculate offset in data coordinates
                            xlim = ax.get_xlim()
                            ylim = ax.get_ylim()
                            x_range = xlim[1] - xlim[0]
                            y_range = ylim[1] - ylim[0]

                            x_pos = event.xdata + 0.02 * x_range
                            y_pos = event.ydata + 0.05 * y_range
                            line_spacing = 0.05 * y_range

                            # Line 1: Ticker and milestone (bold, black)
                            line1_text = f"{rect_info['ticker']} ({rect_info['milestone_label']})"
                            annot_line1.set_position((x_pos, y_pos))
                            annot_line1.set_text(line1_text)
                            annot_line1.set_color('black')
                            annot_line1.set_visible(True)

                            # Line 2: Performance (colored red/green)
                            line2_text = f"Performance: {perf_str}"
                            annot_line2.set_position((x_pos, y_pos - line_spacing))
                            annot_line2.set_text(line2_text)
                            annot_line2.set_color(perf_color)
                            annot_line2.set_visible(True)

                            # Line 3: Volume (colored based on volume change)
                            line3_text = f"Volume: {volume_str}"
                            annot_line3.set_position((x_pos, y_pos - 2*line_spacing))
                            annot_line3.set_text(line3_text)
                            annot_line3.set_color(volume_color)
                            annot_line3.set_visible(True)

                            fig.canvas.draw_idle()
                            return

                # Mouse not over any rectangle
                if annot_line1.get_visible():
                    annot_line1.set_visible(False)
                    annot_line2.set_visible(False)
                    annot_line3.set_visible(False)

                    # Reset highlighting
                    highlight_rect.set_visible(False)
                    if current_highlighted_ticker[0] is not None:
                        ticker = current_highlighted_ticker[0]

                        # Reset line highlighting
                        if ticker in line_objects:
                            line = line_objects[ticker]['line']
                            line.set_linewidth(line_objects[ticker]['original_linewidth'])
                            line.set_alpha(line_objects[ticker]['original_alpha'])
                            line.set_zorder(2)  # Reset to original zorder

                        # Reset table row highlighting
                        if ticker in table_cells_by_ticker and table_obj[0] is not None:
                            table = table_obj[0]
                            ticker_info = table_cells_by_ticker[ticker]
                            for cell_idx, (row, col) in enumerate(ticker_info['cells']):
                                original_color = ticker_info['original_colors'][cell_idx]
                                table[(row, col)].set_facecolor(original_color)

                        current_highlighted_ticker[0] = None

                    fig.canvas.draw_idle()

            # Connect the hover event
            fig.canvas.mpl_connect("motion_notify_event", on_hover)

    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Change (%)', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    legend = ax.legend(loc='upper left')

    # Colorize legend text based on percentage change
    for i, item in enumerate(items_with_pct):
        pct_change = item['pct_change']
        legend_text = legend.get_texts()[i]
        if pct_change >= 0:
            legend_text.set_color('green')
        else:
            legend_text.set_color('red')

    ax.grid(True, alpha=0.3, zorder=1)
    plt.xticks(rotation=45)

    # Draw milestone markers and create performance table
    if milestone_dates:
        # Draw vertical lines at milestone dates
        for i, milestone_date in enumerate(milestone_dates):
            ax.axvline(x=milestone_date, color='red', linestyle=':', linewidth=1, alpha=0.5, zorder=3)

        # Collect performance data at milestones
        # Include start date (0%) and end date
        all_dates = [items_with_pct[0]['df'].index[0]] + milestone_dates + [items_with_pct[0]['df'].index[-1]]
        all_labels = ['Start'] + (milestone_labels if milestone_labels else [f'M{i+1}' for i in range(len(milestone_dates))]) + ['End']

        # Build table data (transposed: rows = tickers, columns = dates)
        # Each ticker gets TWO rows: one for percentage, one for volume
        table_data = []
        # Track percentage values for coloring and row types
        pct_values = []
        row_types = []  # 'header', 'ticker', 'pct', 'vol'

        # Header row: ['Ticker', 'Start\n2024-01-01', '3mo\n2024-04-01', ...]
        header_row = ['Ticker'] + [f"{label}\n{date.strftime('%Y-%m-%d')}" for label, date in zip(all_labels, all_dates)]
        table_data.append(header_row)
        pct_values.append([None] * len(header_row))
        row_types.append('header')

        # Data rows: two rows per ticker (percentage + volume)
        for item in items_with_pct:
            ticker = item['ticker']
            df = item['df']
            start_price = item['start_price']
            is_benchmark = item['is_benchmark']

            # Add (benchmark) suffix for benchmark in table
            ticker_label = f"{ticker}\n(benchmark)" if is_benchmark else ticker

            pct_row = [ticker_label]
            vol_row = ['']  # Empty for merged appearance
            pct_row_values = [None]
            vol_row_values = [None]
            previous_volume = None

            for date_idx, date in enumerate(all_dates):
                # Find closest date in the dataframe for price
                try:
                    idx = df.index.get_indexer([date], method='nearest')[0]
                    if idx >= 0 and idx < len(df):
                        price_at_date = df['Close'].iloc[idx]
                        pct_at_date = ((price_at_date - start_price) / start_price) * 100
                        sign = '+' if pct_at_date >= 0 else ''

                        # Percentage row
                        pct_row.append(f"{sign}{pct_at_date:.2f}%")
                        pct_row_values.append(pct_at_date)

                        # Volume row - show sum of volumes between milestones
                        if date_idx == 0:
                            # First date (Start) - no period before it
                            vol_row.append('-')
                            vol_row_values.append(None)
                        else:
                            # Sum volumes from previous date to current date
                            prev_date = all_dates[date_idx - 1]
                            try:
                                mask = (df.index >= prev_date) & (df.index <= date)
                                period_df = df.loc[mask]

                                if 'Volume' in period_df.columns and len(period_df) > 0:
                                    volume_sum = period_df['Volume'].sum()
                                    if pd.notna(volume_sum) and volume_sum > 0:
                                        formatted_vol = format_volume(volume_sum)
                                        if previous_volume is not None and previous_volume > 0:
                                            vol_pct_change = ((volume_sum - previous_volume) / previous_volume) * 100
                                            vol_sign = '+' if vol_pct_change >= 0 else ''
                                            vol_row.append(f"{formatted_vol} ({vol_sign}{vol_pct_change:.2f}%)")
                                            vol_row_values.append(vol_pct_change)
                                        else:
                                            # First period with volume - no previous to compare
                                            vol_row.append(formatted_vol)
                                            vol_row_values.append(None)
                                        previous_volume = volume_sum
                                    else:
                                        vol_row.append('-')
                                        vol_row_values.append(None)
                                else:
                                    vol_row.append('-')
                                    vol_row_values.append(None)
                            except:
                                vol_row.append('-')
                                vol_row_values.append(None)
                    else:
                        pct_row.append('N/A')
                        pct_row_values.append(None)
                        vol_row.append('N/A')
                        vol_row_values.append(None)
                except:
                    pct_row.append('N/A')
                    pct_row_values.append(None)
                    vol_row.append('N/A')
                    vol_row_values.append(None)

            table_data.append(pct_row)
            pct_values.append(pct_row_values)
            row_types.append('pct')

            table_data.append(vol_row)
            pct_values.append(vol_row_values)
            row_types.append('vol')

        # Create table
        num_cols = len(header_row)
        table = table_ax.table(cellText=table_data, cellLoc='center', loc='center',
                              colWidths=[0.12] + [0.88 / (num_cols - 1)] * (num_cols - 1))
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 1.8)

        # Store table reference for hover handler
        table_obj[0] = table

        # Style header row
        for i in range(num_cols):
            table[(0, i)].set_facecolor('#40466e')
            table[(0, i)].set_text_props(weight='bold', color='white')

        # Style data rows and store table cell references for highlighting
        # Note: table_cells_by_ticker is already defined in the heatmap section above
        ticker_index = 0
        current_ticker = None

        for i in range(1, len(table_data)):
            row_type = row_types[i]

            # Determine background color (alternate per ticker pair)
            if row_type == 'pct':
                ticker_index += 1
                # Extract ticker from the first cell (may have \n(benchmark))
                ticker_text = table_data[i][0]
                current_ticker = ticker_text.split('\n')[0]  # Get ticker before any newline
                table_cells_by_ticker[current_ticker] = {
                    'rows': [i, i+1],  # pct row and vol row
                    'cells': [],
                    'original_colors': []
                }

            bg_color = '#f0f0f0' if ticker_index % 2 == 0 else 'white'

            for j in range(num_cols):
                # Set background color
                table[(i, j)].set_facecolor(bg_color)

                # Store cell reference and original color for this ticker
                if current_ticker and current_ticker in table_cells_by_ticker:
                    table_cells_by_ticker[current_ticker]['cells'].append((i, j))
                    table_cells_by_ticker[current_ticker]['original_colors'].append(bg_color)

                # Style first column (ticker names and empty cells)
                if j == 0:
                    if row_type == 'pct':
                        table[(i, j)].set_text_props(weight='bold', va='center')
                        # Hide bottom edge to merge with volume cell below
                        table[(i, j)].visible_edges = 'LTR'  # Left, Top, Right (no Bottom)
                    elif row_type == 'vol':
                        # Make empty cell blend with the ticker cell above
                        table[(i, j)].set_text_props(fontsize=6, va='top')
                        # Hide top edge to merge with ticker cell above
                        table[(i, j)].visible_edges = 'LBR'  # Left, Bottom, Right (no Top)

                # Color percentage values in pct rows
                elif row_type == 'pct' and pct_values[i][j] is not None:
                    pct_val = pct_values[i][j]
                    if pct_val >= 0:
                        table[(i, j)].set_text_props(color='green', weight='bold')
                    else:
                        table[(i, j)].set_text_props(color='red', weight='bold')

                # Color volume percentage values in vol rows
                elif row_type == 'vol' and pct_values[i][j] is not None:
                    vol_pct_val = pct_values[i][j]
                    if vol_pct_val >= 0:
                        table[(i, j)].set_text_props(color='green')
                    else:
                        table[(i, j)].set_text_props(color='red')

    plt.tight_layout()

    plt.show()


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
  %(prog)s AAPL GOOGL --period 1y --milestones "3mo,6mo,9mo"  # Mark milestones with table

Period formats:
  - Relative: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
  - Date range: YYYY-MM-DD:YYYY-MM-DD

Milestone formats:
  - Days: 1d, 5d, 10d, 30d
  - Weeks: 1w, 2w, 4w
  - Months: 1mo, 3mo, 6mo
  - Years: 1y, 2y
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
        '-m', '--milestones',
        help='Comma-separated list of durations to mark (e.g., "1mo,3mo,6mo") - shows vertical lines and performance table'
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

    # Parse milestones if specified
    milestone_dates = None
    milestone_labels = None
    if args.milestones:
        try:
            # Get the start date from the first stock's data
            first_stock_df = list(stock_data.values())[0]
            data_start_date = first_stock_df.index[0]

            # Parse milestone durations
            milestone_strs = [m.strip() for m in args.milestones.split(',')]
            milestone_dates = []
            milestone_labels = []

            for milestone_str in milestone_strs:
                duration = parse_duration(milestone_str)
                milestone_date = data_start_date + duration

                # Make sure milestone is within the data range
                if milestone_date <= first_stock_df.index[-1]:
                    milestone_dates.append(milestone_date)
                    milestone_labels.append(milestone_str)
                else:
                    print(f"Warning: Milestone '{milestone_str}' is beyond the data range, skipping", file=sys.stderr)

            if not milestone_dates:
                print("Warning: No valid milestones within data range", file=sys.stderr)
                milestone_dates = None
                milestone_labels = None

        except ValueError as e:
            print(f"Error parsing milestones: {e}", file=sys.stderr)
            milestone_dates = None
            milestone_labels = None

    # Plot the data
    plot_stock_data(stock_data, title=title, benchmark_data=benchmark_data,
                   milestone_dates=milestone_dates, milestone_labels=milestone_labels)


if __name__ == '__main__':
    main()
