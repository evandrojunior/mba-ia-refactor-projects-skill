from datetime import datetime, timezone


def utc_now():
    """Agora em UTC, sem fuso, no mesmo formato das datas já gravadas."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
