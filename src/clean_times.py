"""Calendar and clock conversion (spec sections 3.2 and 4.2)."""
from datetime import datetime, timedelta


def julian_to_gregorian(year, month, day, hour=0, minute=0):
    """Convert a Julian calendar date to a Gregorian datetime."""
    a = (14 - month) // 12
    y, m = year + 4800 - a, month + 12 * a - 3
    jdn = day + (153 * m + 2) // 5 + 365 * y + y // 4 - 32083
    return datetime.fromordinal(jdn - 1721425) + timedelta(hours=hour, minutes=minute)


def to_china_time(local, utc_offset_hours):
    """Convert a local birth time to UTC+8 (clock variant)."""
    return local + timedelta(hours=8 - utc_offset_hours)
