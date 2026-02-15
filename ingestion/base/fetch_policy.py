from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Optional


class DataDomain(str, Enum):
    MARKET = "market"
    NEWS = "news"
    MACRO = "macro"


def _resolve_now(reference_time: Optional[datetime]) -> datetime:
    if reference_time is None:
        return datetime.now(timezone.utc)
    return reference_time


# ---------------------------------------------------
# MARKET
# ---------------------------------------------------

def market_fetch_window(last_timestamp, reference_time=None):
    """
    Fetch only fully completed trading days.
    Allows test-time override via reference_time.
    """

    now = _resolve_now(reference_time)

    yesterday = datetime(
        now.year, now.month, now.day, tzinfo=timezone.utc
    ) - timedelta(days=1)

    if last_timestamp is None:
        start = yesterday - timedelta(days=365)
        end = yesterday
        return start, end

    start = last_timestamp + timedelta(days=1)
    end = yesterday

    if start > end:
        return None, None

    return start, end


# ---------------------------------------------------
# NEWS
# ---------------------------------------------------

def news_fetch_window(last_timestamp, reference_time=None):
    now = _resolve_now(reference_time)

    if last_timestamp is None:
        return now - timedelta(days=30), now

    return last_timestamp, now


# ---------------------------------------------------
# MACRO
# ---------------------------------------------------

def macro_fetch_window(last_timestamp, reference_time=None):
    now = _resolve_now(reference_time)

    if last_timestamp is None:
        return now - timedelta(days=365 * 5), now

    return last_timestamp, now


FETCH_POLICY = {
    DataDomain.MARKET: market_fetch_window,
    DataDomain.NEWS: news_fetch_window,
    DataDomain.MACRO: macro_fetch_window
}