import pandas as pd

def fetch_data():
    data = {
        "date": ["2026-05-01", "2026-05-02", "2026-05-03"],
        "sales": [100, 150, 130],
        "users": [10, 15, 13]
    }
    return pd.DataFrame(data)
