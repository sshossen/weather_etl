import pandas as pd

def assert_non_empty(df: pd.DataFrame, msg: str):
    if df.empty:
        raise ValueError(msg)

def assert_date_valid(df: pd.DataFrame, date_col="date"):
    if date_col not in df.columns:
        raise ValueError(f"Missing columns: {date_col}")
    if df[date_col].isna().any():
        raise ValueError("Invalid date present")
    
def basic_checks(tidy: pd.DataFrame, monthly: pd.DataFrame):
    assert_non_empty(tidy, "no daily rows produced")
    assert_date_valid(tidy, "date")
    assert_non_empty(monthly, "monthly summary is empty")