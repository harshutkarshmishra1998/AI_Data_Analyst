import pandas as pd
from pathlib import Path


def load_partitioned_dataset(base_path: str) -> pd.DataFrame:
    """
    Recursively load all parquet files under dataset directory.
    """

    base = Path(base_path)

    if not base.exists():
        raise FileNotFoundError(f"Dataset path not found: {base_path}")

    files = list(base.rglob("*.parquet"))

    if not files:
        raise RuntimeError(f"No parquet files found in {base_path}")

    dfs = []
    for f in files:
        dfs.append(pd.read_parquet(f))

    return pd.concat(dfs, ignore_index=True)