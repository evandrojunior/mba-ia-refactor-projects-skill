"""Time utilities.

A single, canonical source for "current UTC time" across the application.
Naive datetimes are returned on purpose: the SQLite backend stores naive
values, and comparing naive-to-naive avoids the `can't compare offset-naive
and offset-aware datetimes` error that mixing aware/naive values causes.
"""
from datetime import datetime, timezone


def utc_now() -> datetime:
    """Return the current time as a naive UTC datetime (SQLite-friendly)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
