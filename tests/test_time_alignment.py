from analysis.alignment.time_alignment_engine import TimeAlignmentEngine


engine = TimeAlignmentEngine({
    "prices": "data/raw/market_prices",
    "news": "data/raw/news_events",
    "macro": "data/raw/macro_indicators"
})

engine.load_data()
engine.save("data/processed/daily_market_intelligence.parquet")