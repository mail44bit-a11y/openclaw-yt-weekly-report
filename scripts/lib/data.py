"""Data loading and storage for weekly reports."""

import json
import os
from datetime import datetime, timedelta

DATA_DIR = '/data/.openclaw/workspace/projects/yt-analytics/data/weekly'

def ensure_data_dir():
    """Create data directory if it doesn't exist."""
    os.makedirs(DATA_DIR, exist_ok=True)

def get_week_key(date=None):
    """
    Get ISO week key (YYYY-WXX) for a date.
    If date is None, uses current date.
    """
    if date is None:
        date = datetime.now()
    elif isinstance(date, str):
        date = datetime.fromisoformat(date)
    
    year, week, _ = date.isocalendar()
    return f"{year}-W{week:02d}"

def get_week_dates(week_key):
    """
    Get start and end dates for a week key.
    Returns: (start_date, end_date) as date objects
    """
    year, week = week_key.split('-W')
    year = int(year)
    week = int(week)
    
    # ISO week starts on Monday
    jan4 = datetime(year, 1, 4)
    week1_monday = jan4 - timedelta(days=jan4.weekday())
    target_monday = week1_monday + timedelta(weeks=week - 1)
    target_sunday = target_monday + timedelta(days=6)
    
    return target_monday.date(), target_sunday.date()

def load_week(week_key):
    """
    Load weekly data from JSON.
    Returns: dict or None if file doesn't exist
    """
    ensure_data_dir()
    path = os.path.join(DATA_DIR, f"{week_key}.json")
    
    if not os.path.exists(path):
        return None
    
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_week(week_key, data):
    """Save weekly data to JSON."""
    ensure_data_dir()
    path = os.path.join(DATA_DIR, f"{week_key}.json")
    
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def get_previous_week(week_key):
    """Get previous week key."""
    year, week = week_key.split('-W')
    year = int(year)
    week = int(week)
    
    if week == 1:
        # Previous week is last week of previous year
        prev_year = year - 1
        # Dec 28 is always in the last week
        dec28 = datetime(prev_year, 12, 28)
        _, prev_week, _ = dec28.isocalendar()
        return f"{prev_year}-W{prev_week:02d}"
    else:
        return f"{year}-W{week-1:02d}"

def compare_metric(current, previous, key_path):
    """
    Compare nested metric and return diff with arrow.
    
    Args:
        current: current week data
        previous: previous week data (or None)
        key_path: dot-separated path (e.g. "channel.views")
    
    Returns:
        {
            "value": current_value,
            "diff": absolute_diff,
            "pct": percent_change,
            "arrow": "↑" | "↓" | "",
            "text": "↑12%" | "↓5%" | ""
        }
    """
    def get_nested(d, path):
        if d is None:
            return 0
        keys = path.split('.')
        for k in keys:
            if isinstance(d, dict):
                d = d.get(k, 0)
            else:
                return 0
        return d if isinstance(d, (int, float)) else 0
    
    curr_val = get_nested(current, key_path)
    prev_val = get_nested(previous, key_path) if previous else 0
    
    if prev_val == 0:
        return {
            "value": curr_val,
            "diff": 0,
            "pct": 0,
            "arrow": "",
            "text": ""
        }
    
    diff = curr_val - prev_val
    pct = (diff / prev_val) * 100
    
    # Only show arrow if change >= 5%
    if abs(pct) < 5:
        arrow = ""
        text = ""
    else:
        arrow = "↑" if diff >= 0 else "↓"
        text = f"{arrow}{abs(pct):.0f}%"
    
    return {
        "value": curr_val,
        "diff": diff,
        "pct": pct,
        "arrow": arrow,
        "text": text
    }
