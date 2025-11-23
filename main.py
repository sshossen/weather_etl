import pandas as pd
from datetime import date 
from state import next_start_from_state, write_last_loaded
from extract.open_meteo import extract_all
from transform.weather_transform import transform_pipeline
from validate.quality import basic_checks
from config import CITIES, TIMEZONE, DAILY_CSV, MONTHLY_CSV, DAILY_PARQUET, MONTHLY_PARQUET, STATE_PATH, START_DATE
from load.writer import save_csv, save_parquet

def today_iso() -> str:
    return date.today().isoformat()
'''
def merge_incremental(existing_file, new_df):
    try:
        old = pd.read_csv(existing_file)
        old["date"] = pd.to_datetime(old["date"], errors="coerce")
    except FileNotFoundError:
        old = pd.DataFrame(columns=new_df.columns)
    combined = pd.concat([old, new_df], ignore_index=True)
    combined["date"] = pd.to_datetime(combined["date"])
    combined = (
    combined.sort_values(["city", "date"])
            .drop_duplicates(subset=["city","date"], keep="last")
    )
    return combined
'''
def merge_incremental(existing_file, new_df, key_cols, order_col):
    try:
        old = pd.read_csv(existing_file)
        if order_col in old.columns:
            old[order_col] = pd.to_datetime(old[order_col], errors="coerce")
    except FileNotFoundError:
        old = pd.DataFrame(columns=new_df.columns)

    combined = pd.concat([old, new_df], ignore_index=True)

    if order_col in combined.columns:
        combined[order_col] = pd.to_datetime(combined[order_col], errors="coerce")

    combined = (
        combined.sort_values(key_cols if order_col in key_cols else key_cols + [order_col])
                .drop_duplicates(subset=key_cols, keep="last")
    )
    return combined


def main():
    last_loaded = next_start_from_state(STATE_PATH, START_DATE)
    start = last_loaded
    end = today_iso()

    print(f"Fetching {start} to {end}")

    raw_df = extract_all(CITIES, start, end, TIMEZONE)

    tidy_df, monthly_df = transform_pipeline(raw_df)

    basic_checks(tidy_df, monthly_df)

    # tidy_all = merge_incremental(DAILY_CSV, tidy_df)
    # monthly_all = merge_incremental(MONTHLY_CSV, monthly_df)
    tidy_all = merge_incremental(DAILY_CSV, tidy_df, key_cols=["city", "date"], order_col="date")
    monthly_all = merge_incremental(MONTHLY_CSV, monthly_df, key_cols=["city", "month"], order_col="month")

    save_csv(tidy_all, DAILY_CSV)
    save_csv(monthly_all, MONTHLY_CSV)
    save_parquet(tidy_all, DAILY_PARQUET)
    save_parquet(monthly_all, MONTHLY_PARQUET)

    max_date = pd.to_datetime(tidy_df["date"]).max().date().isoformat()
    write_last_loaded(STATE_PATH, max_date)

    print(f"update state: last_loaded_date = {max_date}")

if __name__ == "__main__":
    main()

