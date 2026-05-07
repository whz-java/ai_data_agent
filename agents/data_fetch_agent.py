import logging
from pathlib import Path

import pandas as pd
import requests

from config import DEFAULT_DATA_DIR

logger = logging.getLogger("ai_data_agent")


def _sample_data() -> pd.DataFrame:
    return pd.DataFrame({
        "date": ["2026-05-01", "2026-05-02", "2026-05-03", "2026-05-04", "2026-05-05"],
        "sales": [100, 150, 130, 180, 210],
        "users": [10, 15, 13, 18, 22],
        "cost": [40, 55, 48, 65, 72],
    })


def _read_csv(path: str) -> pd.DataFrame:
    p = Path(path)
    if not p.is_absolute():
        p = DEFAULT_DATA_DIR / p
    logger.info("Loading CSV: %s", p)
    return pd.read_csv(p)


def _read_json(path: str) -> pd.DataFrame:
    p = Path(path)
    if not p.is_absolute():
        p = DEFAULT_DATA_DIR / p
    logger.info("Loading JSON: %s", p)
    return pd.read_json(p)


def _read_excel(path: str) -> pd.DataFrame:
    p = Path(path)
    if not p.is_absolute():
        p = DEFAULT_DATA_DIR / p
    logger.info("Loading Excel: %s", p)
    return pd.read_excel(p, engine="openpyxl")


def _read_api(url: str) -> pd.DataFrame:
    logger.info("Fetching API: %s", url)
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, list):
        return pd.DataFrame(data)
    if isinstance(data, dict):
        return pd.DataFrame([data])
    raise ValueError(f"Unsupported API response format: {type(data)}")


def fetch_data(source: str = "sample") -> pd.DataFrame:
    """Fetch data from the given source.

    Supported sources:
      - "sample"           : built-in demo data
      - "*.csv"            : CSV file path
      - "*.json"           : JSON file path
      - "*.xlsx / *.xls"   : Excel file path
      - "http(s)://..."    : API endpoint returning JSON
    """
    src_lower = source.lower()
    if source == "sample":
        return _sample_data()
    if src_lower.endswith(".csv"):
        return _read_csv(source)
    if src_lower.endswith(".json"):
        return _read_json(source)
    if src_lower.endswith((".xlsx", ".xls")):
        return _read_excel(source)
    if src_lower.startswith(("http://", "https://")):
        return _read_api(source)
    raise ValueError(f"Unsupported data source: {source}")
