"""
Normalizes each connector's differently-formatted date into a consistent
ISO 8601 UTC string, plus a Unix epoch (seconds) for easy filtering
(e.g. "posted in the last 24 hours").
"""
from datetime import datetime, timezone
import time
import calendar


def from_iso(value) -> tuple[str, int] | tuple[None, None]:
    """RemoteOK / Greenhouse style: '2026-08-01T12:00:00+00:00' or similar."""
    if not value:
        return None, None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat(), int(dt.timestamp())
    except Exception:
        return None, None


def from_struct_time(struct) -> tuple[str, int] | tuple[None, None]:
    """feedparser's *_parsed fields (We Work Remotely RSS)."""
    if not struct:
        return None, None
    try:
        epoch = calendar.timegm(struct)  # struct_time from feedparser is already UTC
        dt = datetime.fromtimestamp(epoch, tz=timezone.utc)
        return dt.isoformat(), epoch
    except Exception:
        return None, None


def from_epoch_millis(value) -> tuple[str, int] | tuple[None, None]:
    """Lever style: integer milliseconds since epoch."""
    if not value:
        return None, None
    try:
        epoch = int(value) // 1000
        dt = datetime.fromtimestamp(epoch, tz=timezone.utc)
        return dt.isoformat(), epoch
    except Exception:
        return None, None


def hours_ago(posted_epoch: int) -> float | None:
    if posted_epoch is None:
        return None
    return (time.time() - posted_epoch) / 3600
