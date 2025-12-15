"""
Data processing functions for stock tracker.
"""

import pandas as pd
import numpy as np


def get_first_nonzero_volume(df):
    """
    Find first non-zero volume as baseline for normalization.

    Args:
        df: DataFrame with Volume column

    Returns:
        float or None: First non-zero volume value, or None if all zero
    """
    if 'Volume' not in df.columns:
        return None
    for vol in df['Volume']:
        if pd.notna(vol) and vol > 0:
            return vol
    return None


def has_sufficient_volume_data(df, threshold=0.5):
    """
    Check if sufficient non-zero volume data exists.

    Args:
        df: DataFrame with Volume column
        threshold: Minimum fraction of days with non-zero volume (0.0 to 1.0)

    Returns:
        bool: True if at least threshold% of days have non-zero volume
    """
    if 'Volume' not in df.columns:
        return False
    total_days = len(df)
    if total_days == 0:
        return False
    nonzero_days = (df['Volume'] > 0).sum()
    return (nonzero_days / total_days) >= threshold


def calculate_normalized_volume(df):
    """
    Calculate normalized volume percentage changes, handling edge cases.

    Args:
        df: DataFrame with Volume column

    Returns:
        Series or None: Normalized volume as percentage changes from baseline, or None if insufficient data
    """
    first_volume = get_first_nonzero_volume(df)
    if first_volume is None:
        return None

    # Calculate normalized volume: ((current - first) / first) * 100
    normalized_volume = ((df['Volume'] - first_volume) / first_volume) * 100

    # Replace zero values with NaN, then interpolate
    normalized_volume = normalized_volume.replace(0, np.nan)
    if normalized_volume.notna().any():
        normalized_volume = normalized_volume.interpolate(method='linear', limit_direction='both')

    return normalized_volume
