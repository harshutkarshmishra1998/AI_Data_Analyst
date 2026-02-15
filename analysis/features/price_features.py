def add_price_features(df):

    df = df.copy()

    df["return_1d"] = df["close"].pct_change()

    df["volatility_30d"] = (
        df["return_1d"]
        .rolling(30)
        .std()
    )

    df["trend_90d"] = (
        df["close"] / df["close"].shift(90) - 1
    )

    return df