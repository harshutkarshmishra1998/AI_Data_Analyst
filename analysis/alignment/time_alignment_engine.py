import pandas as pd

from analysis.alignment.calendar import build_daily_calendar
from analysis.alignment.price_aligner import align_prices_to_calendar
from analysis.alignment.news_aligner import align_news_to_calendar
from analysis.alignment.macro_aligner import align_macro_to_calendar

from analysis.features.price_features import add_price_features
from analysis.features.news_features import add_news_features
from analysis.features.macro_features import add_macro_features

from analysis.alignment.dataset_loader import load_partitioned_dataset
import pandas as pd
from pathlib import Path

class TimeAlignmentEngine:

    def __init__(self, data_paths):
        self.data_paths = data_paths

    # -------------------------------------------------

    # def load_data(self):
    #     self.price_df = pd.read_parquet(self.data_paths["prices"])
    #     self.news_df = pd.read_parquet(self.data_paths["news"])
    #     self.macro_df = pd.read_parquet(self.data_paths["macro"])

    def load_data(self):

        self.price_df = load_partitioned_dataset(
            self.data_paths["prices"]
        )

        self.news_df = load_partitioned_dataset(
            self.data_paths["news"]
        )

        self.macro_df = load_partitioned_dataset(
            self.data_paths["macro"]
        )

        # -------------------------------------------------
        # UNIFIED TIME NORMALIZATION (CRITICAL)
        # -------------------------------------------------

        def normalize_utc(series):
            return (
                pd.to_datetime(series, utc=True)
                .dt.tz_convert("UTC")
                .dt.floor("D")
            )

        self.price_df["datetime"] = normalize_utc(
            self.price_df["datetime"]
        )

        self.news_df["published_timestamp"] = normalize_utc(
            self.news_df["published_timestamp"]
        )

        self.macro_df["date"] = normalize_utc(
            self.macro_df["date"]
        )

    # -------------------------------------------------

    def build_dataset(self):

        start = min(
            self.price_df["datetime"].min(),
            self.news_df["published_timestamp"].min(),
            self.macro_df["date"].min()
        )

        end = max(
            self.price_df["datetime"].max(),
            self.news_df["published_timestamp"].max(),
            self.macro_df["date"].max()
        )

        calendar = build_daily_calendar(start, end)

        prices = align_prices_to_calendar(self.price_df, calendar)
        news = align_news_to_calendar(self.news_df, calendar)
        macro = align_macro_to_calendar(self.macro_df, calendar)

        df = prices.merge(news, on="date")
        df = df.merge(macro, on="date")

        df = add_price_features(df)
        df = add_news_features(df)
        df = add_macro_features(df)

        return df

    # -------------------------------------------------

    # def save(self, output_path):
    #     df = self.build_dataset()
    #     df.to_parquet(output_path, index=False)
    #     print("Unified market dataset saved.")

    def save(self, output_path):

        df = self.build_dataset()

        # ensure directory exists
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        df.to_parquet(output_path, index=False)

        print(f"Unified market dataset saved → {output_path}")