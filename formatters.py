"""Text / duration formatters."""
from datetime import timedelta


def time_to_seconds(t: str) -> int:
    """`3:15`  → 195   |  `1:02:03` → 3723"""
    parts = list(map(int, t.split(":")))
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return 0


def seconds_to_time(sec: int) -> str:
    if sec <= 0:
        return "0:00"
    td = timedelta(seconds=int(sec))
    return str(td) if sec >= 3600 else f"{td.seconds // 60}:{td.seconds % 60:02d}"


def progress_bar(current: int, total: int, length: int = 12) -> str:
    if total <= 0:
        return "▬" * length
    filled = int(length * current / total)
    return "▰" * filled + "▱" * (length - filled)


def get_readable_time(seconds: int) -> str:
    intervals = [("d", 86400), ("h", 3600), ("m", 60), ("s", 1)]
    out = []
    for name, count in intervals:
        v, seconds = divmod(seconds, count)
        if v:
            out.append(f"{v}{name}")
    return " ".join(out) or "0s"
