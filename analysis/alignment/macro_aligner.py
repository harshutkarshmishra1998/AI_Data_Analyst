import pandas as pd


def align_macro_to_calendar(macro_df, calendar_df):

    macro_df = macro_df.copy()

    macro_df["date"] = macro_df["date"].dt.floor("D")

    macro_df = macro_df.sort_values("date")

    merged = calendar_df.merge(
        macro_df[["date", "value"]],
        on="date",
        how="left"
    )

    merged["value"] = merged["value"].ffill()

    return merged.rename(columns={"value": "macro_value"})