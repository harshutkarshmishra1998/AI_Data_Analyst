def add_news_features(df):

    df = df.copy()

    df["news_momentum_7d"] = (
        df["news_count"]
        .rolling(7)
        .sum()
    )

    return df