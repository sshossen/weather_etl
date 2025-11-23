import json, os
from datetime import datetime, timedelta

def read_last_loaded(state_path: str):
    if not os.path.exists(path=state_path):
        return None
    try:
        with open(file=state_path, mode='r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get("last_loaded_date")
    except Exception:
        return None

def write_last_loaded(state_path: str, iso_date: str) -> None:
    with open(file=state_path, mode='w', encoding='utf-8') as f:
        json.dump({"last_loaded_date": iso_date}, f)

def next_start_from_state(state_path: str, default_start: str) -> str:
    last = read_last_loaded(state_path= state_path)
    if last:
        d = datetime.strptime(last, "%Y-%m-%d").date()
        return (d + timedelta(days=1)).isoformat()
    return default_start
    

