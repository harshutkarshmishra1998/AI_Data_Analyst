import pandas as pd
from pathlib import Path


# -----------------------------------------------------
# CONFIG
# -----------------------------------------------------

INPUT_FILE = "data/processed/daily_market_intelligence.parquet"

OUTPUT_DIR = Path("data/human_readable")


# -----------------------------------------------------
# LOAD DATA
# -----------------------------------------------------

def load_dataset(path):
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")
    return pd.read_parquet(path)


# -----------------------------------------------------
# EXPORT FUNCTIONS
# -----------------------------------------------------

def export_csv(df):
    path = OUTPUT_DIR / "daily_market_intelligence.csv"
    df.to_csv(path, index=False)
    print("CSV exported →", path)


# def export_excel(df):
#     path = OUTPUT_DIR / "daily_market_intelligence.xlsx"
#     df.to_excel(path, index=False)
#     print("Excel exported →", path)

def export_excel(df):

    path = OUTPUT_DIR / "daily_market_intelligence.xlsx"

    # Excel cannot handle timezone-aware datetimes
    df_export = df.copy()

    for col in df_export.columns:
        if pd.api.types.is_datetime64_any_dtype(df_export[col]) and df_export[col].dt.tz is not None:
            df_export[col] = df_export[col].dt.tz_localize(None)

    df_export.to_excel(path, index=False)

    print("Excel exported →", path)


def export_summary(df):
    path = OUTPUT_DIR / "dataset_summary.txt"
    with open(path, "w") as f:
        f.write("DATASET SUMMARY\n")
        f.write("=" * 40 + "\n\n")
        f.write(str(df.describe(include="all")))
    print("Summary exported →", path)


def print_preview(df):
    print("\nDATA PREVIEW (last 10 rows)")
    print("=" * 50)
    print(df.tail(10))


# -----------------------------------------------------
# MAIN
# -----------------------------------------------------

def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = load_dataset(INPUT_FILE)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    export_csv(df)
    export_excel(df)
    export_summary(df)
    print_preview(df)


if __name__ == "__main__":
    main()