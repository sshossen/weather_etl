import pandas as pd
from pathlib import Path

def ensure_dir(path: str):
    Path(path).parent.mkdir(parents=True, exist_ok=True)

def save_csv(df: pd.DataFrame, path: str):
    ensure_dir(path)
    df.to_csv(path, index=False)
    print(f"✅ Saved {path}")

def save_parquet(df: pd.DataFrame, path: str):
    ensure_dir(path)
    df.to_parquet(path, index=False)
    print(f"✅ Saved {path}")

