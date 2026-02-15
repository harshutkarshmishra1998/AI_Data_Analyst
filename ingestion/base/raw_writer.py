from pathlib import Path
import pandas as pd


BASE_RAW_PATH = Path("data/raw")


def write_partitioned_parquet(df, dataset, source, entity):
    path = BASE_RAW_PATH / dataset / f"source={source}" / f"entity={entity}"
    path.mkdir(parents=True, exist_ok=True)

    file_path = path / "data.parquet"

    if file_path.exists():
        existing = pd.read_parquet(file_path)
        df = pd.concat([existing, df], ignore_index=True).drop_duplicates()

    df.to_parquet(file_path, index=False)