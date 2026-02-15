import pandas as pd
from pathlib import Path


RAW_DATA_ROOT = Path("data/raw")
OUTPUT_ROOT = Path("data/human_readable/raw_exports")


# -----------------------------------------------------
# UTILITIES
# -----------------------------------------------------

def load_all_parquet_files(folder: Path):

    parquet_files = list(folder.rglob("*.parquet"))

    if not parquet_files:
        return None

    dfs = []
    for file in parquet_files:
        dfs.append(pd.read_parquet(file))

    return pd.concat(dfs, ignore_index=True)


def remove_timezone_for_excel(df):
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]) and df[col].dt.tz is not None:
            df[col] = df[col].dt.tz_localize(None)
    return df


# -----------------------------------------------------
# EXPORT SINGLE DATASET
# -----------------------------------------------------

def export_dataset(dataset_path: Path):

    dataset_name = dataset_path.name
    print(f"\nProcessing dataset: {dataset_name}")

    df = load_all_parquet_files(dataset_path)

    if df is None:
        print("No parquet files found")
        return

    print("Records:", len(df))
    print("Columns:", list(df.columns))

    # output folder
    out_dir = OUTPUT_ROOT / dataset_name
    out_dir.mkdir(parents=True, exist_ok=True)

    # CSV
    csv_path = out_dir / f"{dataset_name}.csv"
    df.to_csv(csv_path, index=False)

    # Excel (timezone-safe)
    excel_path = out_dir / f"{dataset_name}.xlsx"
    df_excel = remove_timezone_for_excel(df)
    df_excel.to_excel(excel_path, index=False)

    # summary
    summary_path = out_dir / f"{dataset_name}_summary.txt"
    with open(summary_path, "w") as f:
        f.write(f"DATASET: {dataset_name}\n")
        f.write("=" * 50 + "\n\n")
        f.write("ROWS:\n")
        f.write(str(len(df)) + "\n\n")
        f.write("COLUMNS:\n")
        f.write(str(list(df.columns)) + "\n\n")
        f.write("DESCRIBE:\n")
        f.write(str(df.describe(include="all")))

    print("Exported →", out_dir)


# -----------------------------------------------------
# MAIN
# -----------------------------------------------------

def main():

    if not RAW_DATA_ROOT.exists():
        raise FileNotFoundError("Raw data directory not found")

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

    print("\nScanning raw data lake...")
    print("=" * 60)

    datasets = [p for p in RAW_DATA_ROOT.iterdir() if p.is_dir()]

    for dataset in datasets:
        export_dataset(dataset)

    print("\nALL RAW DATA EXPORTED")
    print("Location:", OUTPUT_ROOT)


if __name__ == "__main__":
    main()