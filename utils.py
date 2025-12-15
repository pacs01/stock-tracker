"""
Utility functions for stock tracker.
"""

from datetime import datetime, timedelta


def parse_time_period(period_str):
    """
    Parse time period string and return start and end dates.

    Supports:
    - Relative periods: 1d, 5d, 1mo, 2mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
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
    predefined_periods = ['1d', '5d', '1mo', '2mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max']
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
