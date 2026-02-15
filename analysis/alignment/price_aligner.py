import pandas as pd


def align_prices_to_calendar(price_df, calendar_df):

    price_df = price_df.copy()

    # keep pandas datetime, do NOT convert to .date
    price_df["date"] = price_df["datetime"].dt.floor("D")

    price_df = price_df.sort_values("date")

    merged = calendar_df.merge(
        price_df[["date", "close"]],
        on="date",
        how="left"
    )

    merged["close"] = merged["close"].ffill()

    return merged