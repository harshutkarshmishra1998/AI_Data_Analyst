import pandas as pd


def build_daily_calendar(start_date, end_date):

    return pd.DataFrame({
        "date": pd.date_range(
            start=start_date,
            end=end_date,
            freq="D",
            tz="UTC"
        )
    })