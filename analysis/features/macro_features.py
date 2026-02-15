def add_macro_features(df):

    df = df.copy()

    df["macro_change"] = df["macro_value"].diff()

    return df