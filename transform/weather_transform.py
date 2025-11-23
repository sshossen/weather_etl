import pandas as pd

def normazlize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {
        "time" : "date",
        "temperature_2m_max" : "tmax_c",
        "temperature_2m_min" : "tmin_c",
        "precipitation_sum" : "percip_mm"
    }
    return df.rename(columns=rename_map).copy()

def parse_and_types(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out['date'] = pd.to_datetime(out['date'], format='%Y-%m-%d', errors='coerce')
    for col in ['tmax_c', 'tmin_c', 'percip_mm']:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors='coerce')
    return out

def add_derived(df:pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out['t_range_c'] = out['tmax_c'] - out['tmin_c']
    out['month'] = out['date'].dt.to_period('M').astype('str')
    return out 

def monthly_summary(df:pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(['city', 'month'])
            .agg(
            days = ('date', 'count'),
            tmax_c_mean = ('tmax_c', 'mean'),
            tmin_c_mean = ('tmin_c', 'mean'),
            percip_mm_sum = ('percip_mm', 'sum'),
            t_range_c_mean = ('t_range_c', 'mean')
        )
        .reset_index()
        .round(2)
    )

def transform_pipeline(df: pd.DataFrame):
    tidy = df.pipe(normazlize_columns).pipe(parse_and_types).pipe(add_derived)
    monthly = monthly_summary(tidy)
    return tidy, monthly