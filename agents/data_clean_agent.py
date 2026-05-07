import logging

import pandas as pd
import numpy as np

logger = logging.getLogger("ai_data_agent")

SAFE_DIV_EPSILON = 1e-8


def _remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    if removed > 0:
        logger.warning("Removed %d duplicate rows", removed)
    return df


def _handle_missing(df: pd.DataFrame, strategy: str, fill_value: object) -> pd.DataFrame:
    before = len(df)
    na_counts = df.isna().sum()
    total_na = na_counts.sum()
    if total_na == 0:
        return df

    if strategy == "drop":
        df = df.dropna()
        logger.info("Dropped %d rows with missing values", before - len(df))
    elif strategy == "fill":
        for col in df.columns:
            if df[col].isna().any():
                if fill_value is not None:
                    df[col] = df[col].fillna(fill_value)
                elif pd.api.types.is_numeric_dtype(df[col]):
                    df[col] = df[col].fillna(df[col].median())
                else:
                    df[col] = df[col].fillna(df[col].mode().iloc[0] if not df[col].mode().empty else "unknown")
        logger.info("Filled %d missing values across %d columns", total_na, (na_counts > 0).sum())
    return df


def _detect_outliers(df: pd.DataFrame, method: str, threshold: float) -> pd.DataFrame:
    if method == "none":
        return df
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    total_removed = 0
    for col in numeric_cols:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - threshold * iqr
        upper = q3 + threshold * iqr
        mask = (df[col] >= lower) & (df[col] <= upper)
        removed = (~mask).sum()
        if removed > 0:
            df = df[mask]
            total_removed += removed
            logger.warning(
                "Column '%s': removed %d outliers (bounds: %.2f - %.2f)", col, removed, lower, upper
            )
    if total_removed > 0:
        logger.info("Outlier removal: %d rows dropped total", total_removed)
    return df


def _safe_ratio(df: pd.DataFrame, numerator_col: str, denominator_col: str, new_col: str) -> pd.DataFrame:
    denom = df[denominator_col].replace(0, np.nan)
    df[new_col] = df[numerator_col] / denom.fillna(SAFE_DIV_EPSILON)
    zero_rows = (df[denominator_col] == 0).sum()
    if zero_rows > 0:
        logger.warning(
            "Column '%s' has %d zero(s); '%s' set to large value for those rows",
            denominator_col, zero_rows, new_col,
        )
    return df


def clean_data(
    df: pd.DataFrame,
    drop_duplicates: bool = True,
    missing_strategy: str = "fill",
    fill_value: object = None,
    outlier_method: str = "iqr",
    outlier_threshold: float = 1.5,
    ratio_pairs: list[tuple[str, str, str]] | None = None,
) -> pd.DataFrame:
    """Clean the input DataFrame.

    Parameters
    ----------
    df : DataFrame to clean.
    missing_strategy : "drop" or "fill".
    fill_value : value to fill missing cells (None = auto: median for numeric, mode for others).
    outlier_method : "iqr" or "none".
    outlier_threshold : multiplier for IQR bounds.
    ratio_pairs : list of (numerator, denominator, new_column) tuples.
    """
    logger.info(
        "Cleaning: shape=%s, missing=%s, outliers=%s",
        df.shape, missing_strategy, outlier_method,
    )

    if drop_duplicates:
        df = _remove_duplicates(df)

    df = _handle_missing(df, missing_strategy, fill_value)

    if outlier_method != "none":
        df = _detect_outliers(df, outlier_method, outlier_threshold)

    if ratio_pairs:
        for num_col, den_col, new_col in ratio_pairs:
            df = _safe_ratio(df, num_col, den_col, new_col)

    # Strip whitespace from string columns
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype(str).str.strip()

    # Attempt to convert date columns
    for col in df.columns:
        if "date" in col.lower() or "time" in col.lower():
            try:
                df[col] = pd.to_datetime(df[col])
            except (ValueError, TypeError):
                pass

    logger.info("Cleaning complete: shape=%s", df.shape)
    return df
