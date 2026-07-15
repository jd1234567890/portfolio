"""
Reusable EDA (Exploratory Data Analysis) utilities.

Powers the EDA Tool Streamlit page — provides all the analytical
functions the page displays. Kept separate from UI code so the
same logic can be used from a notebook or another app if needed.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


# ============================================================================
# Data loading & basic overview
# ============================================================================
def load_csv(file_obj, **kwargs) -> pd.DataFrame:
    """Load a CSV file (from an upload or path) into a DataFrame.

    Args:
        file_obj: Either a file path or a file-like object (e.g. Streamlit uploader)
        **kwargs: Passed directly to pd.read_csv (encoding, delimiter, etc.)
    Returns:
        The loaded DataFrame.
    """
    # sensible defaults but caller can override
    read_kwargs = {"encoding": "utf-8"}
    read_kwargs.update(kwargs)
    return pd.read_csv(file_obj, **read_kwargs)


def basic_info(df: pd.DataFrame) -> dict[str, Any]:
    """Extract high-level info about the DataFrame.

    Returns a dict with rows, columns, memory, duplicates counts —
    the kind of summary you'd start any EDA session with.
    """
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "memory_mb": df.memory_usage(deep=True).sum() / 1_048_576,
        "duplicated_rows": df.duplicated().sum(),
        "numeric_cols": len(df.select_dtypes(include=[np.number]).columns),
        "categorical_cols": len(df.select_dtypes(include=["object", "category"]).columns),
        "datetime_cols": len(df.select_dtypes(include=["datetime64"]).columns),
        "bool_cols": len(df.select_dtypes(include=["bool"]).columns),
    }


def column_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per-column stats: dtype, non-null count, null %, unique count.

    Returns a DataFrame — one row per column of the input.
    """
    summary = pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "non_null": df.notna().sum(),
        "null_count": df.isnull().sum(),
        "null_pct": (df.isnull().mean() * 100).round(2),
        "unique": df.nunique(),
        "unique_pct": (df.nunique() / len(df) * 100).round(2),
    })
    return summary.reset_index().rename(columns={"index": "column"})


# ============================================================================
# Missing values
# ============================================================================
def missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Detailed missing-value report, sorted by severity.

    Only returns columns that actually have missing values.
    Useful for a table like "these are your problem columns".
    """
    null_counts = df.isnull().sum()
    null_pct = (df.isnull().mean() * 100).round(2)

    result = pd.DataFrame({
        "column": null_counts.index,
        "null_count": null_counts.values,
        "null_pct": null_pct.values,
    })
    # Only columns with any missing values, sorted worst first
    result = result[result["null_count"] > 0].sort_values("null_pct", ascending=False)
    return result.reset_index(drop=True)


# ============================================================================
# Numeric column analysis
# ============================================================================
def numeric_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Descriptive statistics for numeric columns.

    Extends pandas' describe() with skewness, kurtosis, and outlier count.
    """
    num_df = df.select_dtypes(include=[np.number])
    if num_df.empty:
        return pd.DataFrame()

    # Standard describe outputs
    stats = num_df.describe().T.round(3)

    # Distribution shape
    stats["skew"] = num_df.skew().round(3)
    stats["kurtosis"] = num_df.kurtosis().round(3)

    # Outlier count using IQR method (values outside Q1-1.5*IQR to Q3+1.5*IQR)
    stats["outliers"] = [count_outliers_iqr(num_df[col]) for col in num_df.columns]

    return stats.reset_index().rename(columns={"index": "column"})


def count_outliers_iqr(series: pd.Series) -> int:
    """Count outliers using the standard IQR method.

    Outlier = value below Q1 - 1.5*IQR or above Q3 + 1.5*IQR.
    """
    s = series.dropna()
    if len(s) == 0:
        return 0
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return int(((s < lo) | (s > hi)).sum())


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation matrix for numeric columns, rounded for display."""
    num_df = df.select_dtypes(include=[np.number])
    if num_df.shape[1] < 2:
        return pd.DataFrame()
    return num_df.corr(numeric_only=True).round(3)


# ============================================================================
# Categorical column analysis
# ============================================================================
def categorical_summary(df: pd.DataFrame, max_unique: int = 50) -> pd.DataFrame:
    """Cardinality summary for categorical columns.

    Args:
        df: The DataFrame to analyse
        max_unique: Cardinality threshold beyond which we warn "too high"
    Returns:
        DataFrame with columns: column, unique count, most common value+freq, cardinality flag
    """
    cat_cols = df.select_dtypes(include=["object", "category"]).columns
    if len(cat_cols) == 0:
        return pd.DataFrame()

    rows = []
    for col in cat_cols:
        s = df[col].dropna()
        if len(s) == 0:
            rows.append({
                "column": col, "unique": 0, "top_value": None,
                "top_freq": 0, "top_pct": 0.0, "cardinality": "empty",
            })
            continue

        vc = s.value_counts()
        top_value = str(vc.index[0])
        # Truncate long strings for display
        if len(top_value) > 30:
            top_value = top_value[:27] + "..."

        rows.append({
            "column": col,
            "unique": s.nunique(),
            "top_value": top_value,
            "top_freq": int(vc.iloc[0]),
            "top_pct": round(vc.iloc[0] / len(s) * 100, 1),
            # Flag columns with too many unique values — encoding will be hard
            "cardinality": (
                "low" if s.nunique() <= 10
                else "medium" if s.nunique() <= max_unique
                else "high"
            ),
        })

    return pd.DataFrame(rows)


def top_values(df: pd.DataFrame, col: str, n: int = 10) -> pd.DataFrame:
    """Get the top N most frequent values in a column, with counts and percentages."""
    s = df[col].dropna()
    vc = s.value_counts().head(n)
    result = pd.DataFrame({
        "value": vc.index.astype(str),
        "count": vc.values,
        "pct": (vc.values / len(s) * 100).round(2),
    })
    return result


# ============================================================================
# Data quality issues (opinionated)
# ============================================================================
def quality_issues(df: pd.DataFrame) -> list[str]:
    """Return a list of human-readable data quality warnings.

    These are the things any decent analyst would flag on first look:
    high-null columns, ID-looking columns, single-value columns, etc.
    """
    issues: list[str] = []

    # Rows with many missing values
    row_null_pct = df.isnull().mean(axis=1)
    heavy_null_rows = (row_null_pct > 0.5).sum()
    if heavy_null_rows > 0:
        issues.append(
            f"⚠️  {heavy_null_rows:,} rows have >50% missing values — "
            f"consider dropping them"
        )

    # Duplicates
    n_dups = df.duplicated().sum()
    if n_dups > 0:
        issues.append(f"⚠️  {n_dups:,} exact duplicate rows found")

    # Columns with only one unique value (useless for modelling)
    for col in df.columns:
        n_unique = df[col].nunique(dropna=True)
        if n_unique == 1:
            issues.append(
                f"⚠️  Column `{col}` has only 1 unique value — safe to drop"
            )
        elif n_unique == 0:
            issues.append(f"⚠️  Column `{col}` is entirely null")

    # Columns that look like IDs (all unique = probably an identifier)
    for col in df.columns:
        if df[col].nunique() == len(df) and len(df) > 100:
            issues.append(
                f"ℹ️  Column `{col}` has all unique values — likely an ID, "
                f"not useful for modelling"
            )

    # Columns with very high missingness
    for col in df.columns:
        null_pct = df[col].isnull().mean() * 100
        if null_pct > 80:
            issues.append(
                f"⚠️  Column `{col}` is {null_pct:.1f}% missing — "
                f"likely unusable"
            )

    if not issues:
        issues.append("✅  No obvious quality issues detected. Nice dataset!")

    return issues
