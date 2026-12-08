from datetime import date, datetime
from zoneinfo import ZoneInfo

from config import TIMEZONE


def today_london():
    """Today's date in London, whatever timezone the computer or server is in."""
    return datetime.now(ZoneInfo(TIMEZONE)).date()