import logging

import pandas as pd
import numpy as np

logger = logging.getLogger("ai_data_agent")


def _describe_numeric(df: pd.DataFrame) -> dict:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        return {}
    desc = df[numeric_cols].describe()
    return {
        col: {
            "count": int(desc.loc["count", col]),
            "mean": round(float(desc.loc["mean", col]), 2),
            "std": round(float(desc.loc["std", col]), 2),
            "min": round(float(desc.loc["min", col]), 2),
            "25%": round(float(desc.loc["25%", col]), 2),
            "50%": round(float(desc.loc["50%", col]), 2),
            "75%": round(float(desc.loc["75%", col]), 2),
            "max": round(float(desc.loc["max", col]), 2),
        }
        for col in numeric_cols
    }


def _trend_analysis(df: pd.DataFrame, date_col: str) -> dict:
    if date_col not in df.columns:
        return {}
    df_sorted = df.sort_values(date_col)
    numeric_cols = df_sorted.select_dtypes(include=[np.number]).columns.tolist()
    trends = {}
    for col in numeric_cols:
        values = df_sorted[col].values
        if len(values) < 2:
            trends[col] = {"growth_rate": None, "direction": "insufficient_data"}
            continue
        growth_rates = []
        for i in range(1, len(values)):
            prev = values[i - 1]
            if prev == 0:
                growth_rates.append(0)
            else:
                growth_rates.append((values[i] - prev) / prev)
        avg_growth = np.mean(growth_rates) if growth_rates else 0
        trends[col] = {
            "growth_rate": round(float(avg_growth), 4),
            "direction": "up" if avg_growth > 0.02 else "down" if avg_growth < -0.02 else "stable",
        }
    return trends


def _correlation_matrix(df: pd.DataFrame) -> dict:
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.shape[1] < 2:
        return {}
    corr = numeric_df.corr().round(3)
    pairs = []
    cols = corr.columns.tolist()
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            pairs.append({
                "col_a": cols[i],
                "col_b": cols[j],
                "coefficient": float(corr.iloc[i, j]),
            })
    pairs.sort(key=lambda x: abs(x["coefficient"]), reverse=True)
    return {"pairs": pairs}


def _find_extremes(df: pd.DataFrame) -> dict:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    result = {}
    for col in numeric_cols:
        if df[col].empty:
            continue
        max_idx = df[col].idxmax()
        min_idx = df[col].idxmin()
        # Find a date-like column for label
        date_col = next((c for c in df.columns if "date" in c.lower()), df.index.name)
        label_max = df.loc[max_idx, date_col] if date_col and date_col in df.columns else str(max_idx)
        label_min = df.loc[min_idx, date_col] if date_col and date_col in df.columns else str(min_idx)
        result[col] = {
            "max": {"value": round(float(df[col].max()), 2), "label": str(label_max)},
            "min": {"value": round(float(df[col].min()), 2), "label": str(label_min)},
        }
    return result


def analyze_data(df: pd.DataFrame) -> dict:
    logger.info("Analyzing: shape=%s, columns=%s", df.shape, list(df.columns))

    date_col = next((c for c in df.columns if "date" in c.lower()), None)

    result = {
        "shape": {"rows": df.shape[0], "columns": df.shape[1]},
        "columns": list(df.columns),
        "numeric_summary": _describe_numeric(df),
        "trends": _trend_analysis(df, date_col) if date_col else {},
        "correlation": _correlation_matrix(df),
        "extremes": _find_extremes(df),
    }

    logger.info("Analysis complete: %d numeric columns analyzed", len(result["numeric_summary"]))
    return result
