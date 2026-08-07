"""
Utility / Helper Functions
===========================
Shared helpers used across multiple modules —
file validation, date formatting, JSON serialisation, etc.
"""

import os
from datetime import datetime


def allowed_file(filename: str, allowed_extensions: set) -> bool:
    """Check if a filename has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def format_datetime(dt: datetime, fmt: str = '%b %d, %Y %I:%M %p') -> str:
    """Human-friendly datetime string."""
    return dt.strftime(fmt) if dt else ''


def ensure_dir(path: str) -> None:
    """Create directory if it doesn't exist."""
    os.makedirs(path, exist_ok=True)
