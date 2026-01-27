"""
Plotting functions for stock tracker.
"""

import sys
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
import pandas as pd

from data_processing import (
    has_sufficient_volume_data,
    calculate_normalized_volume,
    get_first_nonzero_volume
)
from ui import show_figure_with_scrollbar


def find_threshold_crossing(dates, values, threshold):
    """
    Find the first point where values cross the threshold.

    Args:
        dates: Series or array of dates
        values: Series or array of percentage values
        threshold: Percentage threshold to find

    Returns:
        tuple: (date, value) of crossing point, or (None, None) if not crossed
    """
    for i in range(len(values)):
        if pd.notna(values.iloc[i] if hasattr(values, 'iloc') else values[i]):
            if (values.iloc[i] if hasattr(values, 'iloc') else values[i]) >= threshold:
                date_val = dates[i] if hasattr(dates, '__getitem__') else dates.iloc[i]
                value_val = values.iloc[i] if hasattr(values, 'iloc') else values[i]
                return date_val, value_val
    return None, None


def add_hover_tooltip(ax, lines_data, fig):
    """
    Add interactive hover tooltip to a chart axis.

    Args:
        ax: Matplotlib axis to add tooltip to
        lines_data: List of dicts with keys: 'line', 'ticker', 'data_x', 'data_y'
        fig: Matplotlib figure
    """
    # Create annotation (initially invisible)
    annot = ax.annotate("", xy=(0, 0), xytext=(10, 10), textcoords="offset points",
                       bbox=dict(boxstyle="round,pad=0.5", facecolor="white",
                                edgecolor="black", alpha=0.9),
                       arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0"),
                       fontsize=9, visible=False, zorder=100)

    def on_hover(event):
        # Only process if mouse is in this axis
        if event.inaxes != ax:
            if annot.get_visible():
                annot.set_visible(False)
                fig.canvas.draw_idle()
            return

        # Check if we have valid mouse coordinates
        if event.xdata is None or event.ydata is None:
            if annot.get_visible():
                annot.set_visible(False)
                fig.canvas.draw_idle()
            return

        import matplotlib.dates as mdates
        import numpy as np

        # Get all values at the cursor's x-position
        x_mouse = event.xdata
        values_at_cursor = []
        closest_date = None

        for line_info in lines_data:
            line = line_info['line']
            data_x = line_info['data_x']
            data_y = line_info['data_y']

            # Skip if line is not visible
            if not line.get_visible():
                continue

            try:
                # Convert data_x (DatetimeIndex) to matplotlib date numbers
                x_data_numeric = mdates.date2num(data_x.to_pydatetime())

                # Find closest x index
                idx = np.argmin(np.abs(x_data_numeric - x_mouse))

                # Get the y value at this index
                if hasattr(data_y, 'iloc'):
                    py = data_y.iloc[idx]
                else:
                    py = data_y[idx]

                if pd.isna(py):
                    continue

                # Get x value (date)
                if hasattr(data_x, 'iloc'):
                    px = data_x.iloc[idx]
                else:
                    px = data_x[idx]

                # Store the closest date (should be same for all lines)
                if closest_date is None:
                    closest_date = px

                # Store this line's value
                values_at_cursor.append({
                    'ticker': line_info['ticker'],
                    'value': py,
                    'line': line
                })

            except Exception as e:
                # Silently continue on error
                continue

        # Show annotation if we found any values
        if values_at_cursor and closest_date is not None:
            # Sort by percentage descending
            values_at_cursor.sort(key=lambda x: x['value'], reverse=True)

            # Format the annotation text
            date_str = closest_date.strftime('%Y-%m-%d')
            text_lines = [date_str, ""]  # Date on top, then blank line

            for item in values_at_cursor:
                text_lines.append(f"{item['ticker']}: {item['value']:.2f}%")

            text = "\n".join(text_lines)

            # Position at cursor x, use middle of y-axis
            y_pos = event.ydata
            annot.xy = (closest_date, y_pos)
            annot.set_text(text)

            # Use black border for multi-line display
            annot.get_bbox_patch().set_edgecolor('black')
            annot.get_bbox_patch().set_linewidth(2)

            annot.set_visible(True)
            fig.canvas.draw_idle()
        else:
            if annot.get_visible():
                annot.set_visible(False)
                fig.canvas.draw_idle()

    # Connect the hover event
    fig.canvas.mpl_connect("motion_notify_event", on_hover)


def plot_stock_data(stock_data, title="Stock Performance", benchmark_data=None, resolution_dates=None, resolution_labels=None, mark_threshold=None):
    """
    Create a chart with normalized stock performance over time.
    All stocks start at 0% and show relative percentage change.

    Args:
        stock_data: Dictionary mapping ticker to DataFrame
        title: Chart title
        benchmark_data: Optional tuple of (benchmark_ticker, benchmark_df)
        resolution_dates: Optional list of dates for vertical lines
        resolution_labels: Optional list of labels for the resolution periods
        mark_threshold: Optional percentage threshold to mark on all lines
    """
    if not stock_data:
        print("No stock data to plot", file=sys.stderr)
        return

    # Determine if we should show the Combined Index chart (only if 2+ stocks)
    num_stocks = len(stock_data)
    show_combined_index = num_stocks >= 2

    # Create subplots: performance + (optional combined index) + volume
    if show_combined_index:
        fig, (ax, combined_ax, volume_ax) = plt.subplots(3, 1, figsize=(12, 13),
                                                          gridspec_kw={'height_ratios': [3, 2, 2]})
        # Set white backgrounds for all charts
        ax.patch.set_facecolor('white')
        combined_ax.patch.set_facecolor('white')
        volume_ax.patch.set_facecolor('white')
    else:
        fig, (ax, volume_ax) = plt.subplots(2, 1, figsize=(12, 10),
                                             gridspec_kw={'height_ratios': [3, 2]})
        # Set white backgrounds for all charts
        ax.patch.set_facecolor('white')
        volume_ax.patch.set_facecolor('white')
        combined_ax = None  # No combined index chart for single stock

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

    # Store color mapping, volume data, and line data for hover tooltips
    color_mapping = {}
    volume_data_normalized = {}
    performance_lines_data = []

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

        # Store line data for hover tooltip
        performance_lines_data.append({
            'line': line,
            'ticker': ticker,
            'data_x': df.index,
            'data_y': normalized_data
        })

        # Mark threshold crossing if specified
        if mark_threshold is not None:
            cross_date, cross_value = find_threshold_crossing(df.index, normalized_data, mark_threshold)
            if cross_date is not None:
                ax.plot(cross_date, cross_value, 'o', color=line.get_color(), markersize=8, zorder=5)

        # Store color mapping for volume graph
        color_mapping[ticker] = line.get_color()

        # Calculate normalized volume data for volume graph
        if has_sufficient_volume_data(df):
            normalized_volume = calculate_normalized_volume(df)
            if normalized_volume is not None:
                volume_data_normalized[ticker] = normalized_volume
        else:
            print(f"Warning: Insufficient volume data for {ticker}, skipping from volume graph", file=sys.stderr)

    # Draw horizontal threshold line if specified
    if mark_threshold is not None:
        ax.axhline(y=mark_threshold, color='red', linestyle='--', linewidth=1.5, alpha=0.6, zorder=1,
                   label=f'Threshold ({mark_threshold:g}%)')

    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Change (%)', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    legend = ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', borderaxespad=0)
    legend.set_draggable(True)

    # Store legend references for toggle functionality
    legend_map = {ax: legend}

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

    # Add hover tooltip to Stock Performance chart
    add_hover_tooltip(ax, performance_lines_data, fig)

    # Plot Combined Index Performance chart (only if we have 2+ stocks)
    if combined_ax is not None:
        # Calculate combined index: average of all non-benchmark stocks
        non_benchmark_items = [item for item in items_with_pct if not item['is_benchmark']]
        # Get all dates from first stock to ensure alignment
        reference_dates = non_benchmark_items[0]['df'].index

        # Calculate average performance across all non-benchmark stocks for each date
        combined_performance = pd.Series(0.0, index=reference_dates)

        for item in non_benchmark_items:
            df = item['df']
            start_price = item['start_price']
            # Normalize to percentage change
            normalized = ((df['Close'] - start_price) / start_price) * 100
            # Align with reference dates
            normalized = normalized.reindex(reference_dates, method='nearest')
            combined_performance += normalized

        # Average the performance
        combined_performance = combined_performance / len(non_benchmark_items)

        # Calculate percentage change for label
        first_val = combined_performance.iloc[0]
        last_val = combined_performance.iloc[-1]
        combined_pct_change = last_val - first_val  # Already in percentage
        sign = '+' if combined_pct_change >= 0 else ''
        combined_label = f"Combined Index ({sign}{combined_pct_change:.2f}%)"

        # Store line data for hover tooltip
        combined_lines_data = []

        # Plot combined index
        combined_line, = combined_ax.plot(reference_dates, combined_performance, label=combined_label,
                       linewidth=2.5, color='blue', zorder=2)
        combined_lines_data.append({
            'line': combined_line,
            'ticker': 'Combined Index',
            'data_x': reference_dates,
            'data_y': combined_performance
        })
        print(f"Combined Index: {sign}{combined_pct_change:.2f}%")

        # Mark threshold crossing if specified
        if mark_threshold is not None:
            cross_date, cross_value = find_threshold_crossing(reference_dates, combined_performance, mark_threshold)
            if cross_date is not None:
                combined_ax.plot(cross_date, cross_value, 'o', color='blue', markersize=8, zorder=5)

        # Plot benchmark if provided
        if benchmark_data:
            benchmark_ticker, benchmark_df = benchmark_data
            bench_start_price = benchmark_df['Close'].iloc[0]
            bench_normalized = ((benchmark_df['Close'] - bench_start_price) / bench_start_price) * 100

            bench_start_val = bench_normalized.iloc[0]
            bench_end_val = bench_normalized.iloc[-1]
            bench_pct_change = bench_end_val - bench_start_val
            bench_sign = '+' if bench_pct_change >= 0 else ''
            bench_label = f"{benchmark_ticker} ({bench_sign}{bench_pct_change:.2f}%)"

            bench_line, = combined_ax.plot(benchmark_df.index, bench_normalized, label=bench_label,
                           linewidth=2, color='grey', linestyle='--', alpha=0.7, zorder=2)
            combined_lines_data.append({
                'line': bench_line,
                'ticker': benchmark_ticker,
                'data_x': benchmark_df.index,
                'data_y': bench_normalized
            })

            # Mark threshold crossing for benchmark if specified
            if mark_threshold is not None:
                cross_date, cross_value = find_threshold_crossing(benchmark_df.index, bench_normalized, mark_threshold)
                if cross_date is not None:
                    combined_ax.plot(cross_date, cross_value, 'o', color='grey', markersize=8, zorder=5)

        # Draw horizontal threshold line if specified
        if mark_threshold is not None:
            combined_ax.axhline(y=mark_threshold, color='red', linestyle='--', linewidth=1.5, alpha=0.6, zorder=1,
                               label=f'Threshold ({mark_threshold:g}%)')

        # Styling for combined index chart
        combined_ax.set_xlabel('Date', fontsize=12)
        combined_ax.set_ylabel('Change (%)', fontsize=12)
        combined_ax.set_title('Combined Index Performance', fontsize=14, fontweight='bold')
        combined_legend = combined_ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', borderaxespad=0)
        combined_legend.set_draggable(True)

        # Store combined legend reference
        legend_map[combined_ax] = combined_legend

        # Colorize legend text
        combined_legend_texts = combined_legend.get_texts()
        if len(combined_legend_texts) >= 1:
            combined_legend_texts[0].set_color('green' if combined_pct_change >= 0 else 'red')
        if benchmark_data and len(combined_legend_texts) >= 2:
            bench_pct_change = bench_end_val - bench_start_val
            combined_legend_texts[1].set_color('green' if bench_pct_change >= 0 else 'red')

        combined_ax.grid(True, alpha=0.3, zorder=1)

        # Add hover tooltip to Combined Index chart
        add_hover_tooltip(combined_ax, combined_lines_data, fig)

        # Draw vertical resolution lines
        if resolution_dates:
            for i, res_date in enumerate(resolution_dates):
                if i > 0 and i < len(resolution_dates) - 1:
                    combined_ax.axvline(x=res_date, color='red', linestyle=':',
                                      linewidth=1, alpha=0.5, zorder=3)

    # Plot Trading Volume graph
    if volume_data_normalized:
        # Store line data for hover tooltip
        volume_lines_data = []

        # Plot normalized volume for each item (in same order as performance graph)
        for item in items_with_pct:
            ticker = item['ticker']
            df = item['df']
            is_benchmark = item['is_benchmark']

            if ticker not in volume_data_normalized:
                continue

            normalized_vol = volume_data_normalized[ticker]

            # Calculate volume percentage change for label
            first_vol = get_first_nonzero_volume(df)
            last_vol = None
            if first_vol is not None:
                for vol in reversed(df['Volume'].tolist()):
                    if pd.notna(vol) and vol > 0:
                        last_vol = vol
                        break

            if first_vol and last_vol:
                vol_pct_change = ((last_vol - first_vol) / first_vol) * 100
                sign = '+' if vol_pct_change >= 0 else ''
                label = f"{ticker} ({sign}{vol_pct_change:.2f}%)"
            else:
                label = ticker

            # Get stored color from performance graph
            color = color_mapping.get(ticker)

            # Plot with same style as performance graph
            if is_benchmark:
                vol_line, = volume_ax.plot(df.index, normalized_vol, label=label, linewidth=2,
                              color='grey', linestyle='--', alpha=0.7, zorder=2)
            else:
                vol_line, = volume_ax.plot(df.index, normalized_vol, label=label, linewidth=2,
                              color=color, zorder=2)

            # Store line data for hover tooltip
            volume_lines_data.append({
                'line': vol_line,
                'ticker': ticker,
                'data_x': df.index,
                'data_y': normalized_vol
            })

        # Styling for volume graph
        volume_ax.set_xlabel('Date', fontsize=12)
        volume_ax.set_ylabel('Volume Change (%)', fontsize=12)
        volume_ax.set_title('Trading Volume', fontsize=14, fontweight='bold')
        volume_legend = volume_ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', borderaxespad=0)
        volume_legend.set_draggable(True)

        # Store volume legend reference
        legend_map[volume_ax] = volume_legend

        # Colorize legend text based on volume percentage change
        legend_idx = 0
        for item in items_with_pct:
            ticker = item['ticker']
            df = item['df']

            if ticker not in volume_data_normalized:
                continue

            # Calculate volume pct change for color
            first_vol = get_first_nonzero_volume(df)
            last_vol = None
            if first_vol is not None:
                for vol in reversed(df['Volume'].tolist()):
                    if pd.notna(vol) and vol > 0:
                        last_vol = vol
                        break

            if first_vol and last_vol and legend_idx < len(volume_legend.get_texts()):
                vol_pct_change = ((last_vol - first_vol) / first_vol) * 100
                legend_text = volume_legend.get_texts()[legend_idx]
                if vol_pct_change >= 0:
                    legend_text.set_color('green')
                else:
                    legend_text.set_color('red')

            legend_idx += 1

        volume_ax.grid(True, alpha=0.3, zorder=1)

        # Add hover tooltip to Trading Volume chart
        add_hover_tooltip(volume_ax, volume_lines_data, fig)

        # Draw vertical resolution lines (same as performance graph)
        if resolution_dates:
            for i, res_date in enumerate(resolution_dates):
                if i > 0 and i < len(resolution_dates) - 1:
                    volume_ax.axvline(x=res_date, color='red', linestyle=':',
                                     linewidth=1, alpha=0.5, zorder=3)

    # Draw vertical lines at resolution dates
    if resolution_dates:
        # Draw vertical lines at resolution dates (skip first and last to avoid clutter at edges)
        for i, res_date in enumerate(resolution_dates):
            if i > 0 and i < len(resolution_dates) - 1:  # Skip Start and End
                ax.axvline(x=res_date, color='red', linestyle=':', linewidth=1, alpha=0.5, zorder=3)

    # Apply tight layout
    plt.tight_layout(pad=1.5, h_pad=1.0)

    # Add unified event handler for toggling legends with right-click
    def toggle_legend_visibility(event):
        if event.button == 3 and event.inaxes in legend_map:  # Right-click
            legend = legend_map[event.inaxes]
            legend.set_visible(not legend.get_visible())
            fig.canvas.draw_idle()
    fig.canvas.mpl_connect('button_press_event', toggle_legend_visibility)

    # Show figure in scrollable window
    show_figure_with_scrollbar(fig, title=title)
