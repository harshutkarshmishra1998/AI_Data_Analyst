import pandas as pd


def align_news_to_calendar(news_df, calendar_df):

    news_df = news_df.copy()

    news_df["date"] = news_df["published_timestamp"].dt.floor("D")

    daily = news_df.groupby("date").agg(
        news_count=("news_id", "count"),
        avg_sentiment=("relevance_score", "mean")
    ).reset_index()

    merged = calendar_df.merge(daily, on="date", how="left")

    merged["news_count"] = merged["news_count"].fillna(0)
    merged["avg_sentiment"] = merged["avg_sentiment"].fillna(0)

    return merged