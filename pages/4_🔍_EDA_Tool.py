"""
Universal EDA Tool — the second portfolio project.

Visitors upload any CSV and get instant exploratory analysis:
- Data overview & quality checks
- Missing value analysis
- Numeric column distributions & correlations
- Categorical column cardinality

Design goal: whatever the visitor uploads, the tool works — no
hardcoded column names, no dataset-specific assumptions.
"""
import sys
from pathlib import Path

# Add project root to sys.path so we can import from utils/
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.eda_analysis import (
    load_csv,
    basic_info,
    column_summary,
    missing_summary,
    numeric_stats,
    correlation_matrix,
    categorical_summary,
    top_values,
    quality_issues,
)


# ---- Page setup -----------------------------------------------------------
st.set_page_config(page_title="EDA Tool", page_icon="🔍", layout="wide")

st.title("🔍 Universal EDA Tool")
st.caption(
    "Upload any CSV, get instant exploratory analysis: quality checks, "
    "distributions, correlations, and column-level diagnostics."
)


# ============================================================================
# Data source selection — upload OR sample
# ============================================================================
with st.sidebar:
    st.header("Data source")

    # Two options: upload your own, or try a demo dataset
    source = st.radio(
        "Choose:",
        ["Upload a CSV", "Try the wine dataset", "Try the built-in demo"],
        index=1,  # Default to wine (visitors get something to explore immediately)
    )

    uploaded_file = None
    if source == "Upload a CSV":
        uploaded_file = st.file_uploader(
            "Choose a CSV file (max 200MB)", type=["csv"]
        )
        # Advanced options for tricky CSVs
        with st.expander("Advanced parsing options"):
            delimiter = st.selectbox("Delimiter", [",", ";", "\t", "|"], index=0)
            encoding = st.selectbox("Encoding", ["utf-8", "latin-1", "cp1252"], index=0)


# ============================================================================
# Load the selected dataset
# ============================================================================
@st.cache_data(show_spinner="Loading data…")
def get_dataset(source_type: str, upload_bytes: bytes | None,
                delim: str = ",", enc: str = "utf-8") -> pd.DataFrame | None:
    """Load the dataset based on the user's source selection.

    Cached so filtering the same file doesn't reload it every time.
    """
    if source_type == "Try the wine dataset":
        # Use the sample we already ship for the wine project
        for candidate in [
            Path("data/winemag-data-130k-v2.csv"),
            Path("data/winemag-sample.csv"),
        ]:
            if candidate.exists():
                return load_csv(candidate, index_col=0)
        return None

    if source_type == "Try the built-in demo":
        # Generate a small, deliberately-messy demo dataset
        return _build_demo_dataset()

    if source_type == "Upload a CSV" and upload_bytes is not None:
        from io import BytesIO
        return load_csv(BytesIO(upload_bytes), delimiter=delim, encoding=enc)

    return None


def _build_demo_dataset() -> pd.DataFrame:
    """Generate a small demo dataset with realistic messiness.

    Includes: missing values, outliers, high-cardinality column, duplicate rows,
    a constant column, and mixed types. Deliberately imperfect so the EDA tool
    has interesting things to flag.
    """
    rng = np.random.default_rng(42)
    n = 1000

    df = pd.DataFrame({
        "customer_id": range(1, n + 1),   # unique ID (should be flagged)
        "age": rng.normal(35, 12, n).clip(18, 90).astype(int),
        "income": rng.lognormal(10.5, 0.6, n).round(2),   # log-normal → skewed
        "city": rng.choice(
            ["London", "Paris", "Berlin", "Madrid", "Rome", None],
            n, p=[0.3, 0.25, 0.2, 0.1, 0.1, 0.05]
        ),
        "product_category": rng.choice(
            ["Electronics", "Books", "Clothing", "Home", "Sports", "Toys"], n
        ),
        "signup_source": rng.choice(["organic"] * n),   # constant col (flag)
        "purchase_amount": rng.gamma(2, 40, n).round(2),
        "review_score": rng.integers(1, 6, n),
    })

    # Introduce some missingness
    df.loc[rng.choice(n, 50, replace=False), "income"] = np.nan
    df.loc[rng.choice(n, 100, replace=False), "review_score"] = np.nan

    # Add outliers to purchase amount
    outlier_idx = rng.choice(n, 10, replace=False)
    df.loc[outlier_idx, "purchase_amount"] = rng.uniform(5000, 15000, 10).round(2)

    # Add some duplicate rows
    dupes = df.sample(15, random_state=42)
    df = pd.concat([df, dupes], ignore_index=True)

    return df


# Streamlit's cache_data can't hash a file uploader object directly, so we
# read the bytes and pass those in — bytes are hashable.
upload_bytes = uploaded_file.read() if uploaded_file is not None else None
delim = ","
enc = "utf-8"
if source == "Upload a CSV" and uploaded_file is not None:
    delim = delimiter  # from the expander above
    enc = encoding

df = get_dataset(source, upload_bytes, delim, enc)


# ============================================================================
# Guard: nothing to analyse
# ============================================================================
if df is None or df.empty:
    if source == "Upload a CSV":
        st.info(
            "👆 **Upload a CSV file** in the sidebar to get started, "
            "or pick one of the demo datasets."
        )
    else:
        st.warning("Couldn't load the selected dataset.")
    st.stop()


# ============================================================================
# Overview strip — 4 metrics at the top
# ============================================================================
info = basic_info(df)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Rows", f"{info['rows']:,}")
m2.metric("Columns", info["columns"])
m3.metric("Memory", f"{info['memory_mb']:.1f} MB")
m4.metric("Duplicates", f"{info['duplicated_rows']:,}")

st.divider()

# Column-type breakdown as small text
type_summary = (
    f"**Column types:** {info['numeric_cols']} numeric · "
    f"{info['categorical_cols']} categorical · "
    f"{info['datetime_cols']} datetime · "
    f"{info['bool_cols']} boolean"
)
st.markdown(type_summary)


# ============================================================================
# Tabbed content
# ============================================================================
tab_overview, tab_missing, tab_numeric, tab_categorical, tab_quality = st.tabs([
    "Overview", "Missing Values", "Numeric Columns", "Categorical Columns", "Quality Issues"
])


# ---- Tab 1: Overview ------------------------------------------------------
with tab_overview:
    st.subheader("Sample of the data")
    st.dataframe(df.head(20), use_container_width=True)

    st.subheader("Column-by-column summary")
    summary = column_summary(df)
    st.dataframe(summary, use_container_width=True, hide_index=True)

    # Download the summary as CSV
    csv_bytes = summary.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Download column summary (CSV)",
        data=csv_bytes,
        file_name="column_summary.csv",
        mime="text/csv",
    )


# ---- Tab 2: Missing values -----------------------------------------------
with tab_missing:
    missing = missing_summary(df)
    if missing.empty:
        st.success("✅ No missing values in any column. Clean dataset!")
    else:
        st.subheader("Columns with missing values")
        st.dataframe(missing, use_container_width=True, hide_index=True)

        # Bar chart of null percentages
        fig = px.bar(
            missing, x="null_pct", y="column", orientation="h",
            title="Missing values by column (%)",
            color="null_pct",
            color_continuous_scale="Reds",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "**Rule of thumb:** columns with >50% missing are usually not useful. "
            "For <20% missing, imputation (mean/median/mode) is often fine."
        )


# ---- Tab 3: Numeric columns ----------------------------------------------
with tab_numeric:
    num_df = df.select_dtypes(include=[np.number])

    if num_df.empty:
        st.info("No numeric columns in this dataset.")
    else:
        st.subheader("Descriptive statistics")
        stats = numeric_stats(df)
        st.dataframe(stats, use_container_width=True, hide_index=True)

        st.caption(
            "**Skew:** 0 = symmetric, positive = right-tail, negative = left-tail. "
            "|skew| > 1 often benefits from a log transform. "
            "**Outliers:** counted using the IQR method (values >1.5×IQR beyond the quartiles)."
        )

        st.divider()

        # Distribution viewer for a chosen column
        st.subheader("Distribution explorer")
        col_choice = st.selectbox(
            "Pick a numeric column to visualise:",
            num_df.columns.tolist()
        )

        c1, c2 = st.columns(2)
        with c1:
            # Histogram
            fig = px.histogram(
                df, x=col_choice, nbins=40,
                title=f"Distribution of `{col_choice}`",
                color_discrete_sequence=["#378ADD"],
            )
            fig.update_layout(showlegend=False, bargap=0.05)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            # Boxplot — shows outliers clearly
            fig = px.box(
                df, y=col_choice,
                title=f"Boxplot of `{col_choice}` (outliers marked)",
                color_discrete_sequence=["#378ADD"],
            )
            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        # Correlation matrix (only if >= 2 numeric columns)
        if len(num_df.columns) >= 2:
            st.subheader("Correlation matrix")
            corr = correlation_matrix(df)
            fig = px.imshow(
                corr, text_auto=True, aspect="auto",
                color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                title="Pearson correlations between numeric columns",
            )
            st.plotly_chart(fig, use_container_width=True)

            st.caption(
                "Red = positive correlation, blue = negative. |r| > 0.7 is strong; "
                ">0.9 might indicate redundant features (multicollinearity)."
            )


# ---- Tab 4: Categorical columns ------------------------------------------
with tab_categorical:
    cat_summary = categorical_summary(df)

    if cat_summary.empty:
        st.info("No categorical (text) columns in this dataset.")
    else:
        st.subheader("Cardinality overview")
        st.dataframe(cat_summary, use_container_width=True, hide_index=True)

        st.caption(
            "**Cardinality:** *low* (≤10 unique) is easy to encode; "
            "*medium* (up to 50) works with one-hot encoding; "
            "*high* (>50) needs target/frequency encoding or grouping."
        )

        st.divider()

        # Value counts for a picked column
        st.subheader("Top values explorer")
        cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
        cat_choice = st.selectbox(
            "Pick a categorical column:", cat_cols
        )
        top_n = st.slider("How many values to show", 5, 30, 15)

        top = top_values(df, cat_choice, n=top_n)

        c1, c2 = st.columns([2, 3])
        with c1:
            st.dataframe(top, use_container_width=True, hide_index=True)
        with c2:
            fig = px.bar(
                top, x="count", y="value", orientation="h",
                title=f"Top {top_n} values in `{cat_choice}`",
                color="count",
                color_continuous_scale="Tealgrn",
            )
            fig.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)


# ---- Tab 5: Data quality issues ------------------------------------------
with tab_quality:
    st.subheader("Automated data quality checks")
    st.caption(
        "The tool scans for common issues: high-null columns, duplicates, "
        "constant-value columns, ID-like columns, etc."
    )

    issues = quality_issues(df)
    for issue in issues:
        # Colour-code by the emoji at the start
        if issue.startswith("⚠️"):
            st.warning(issue)
        elif issue.startswith("ℹ️"):
            st.info(issue)
        else:
            st.success(issue)


# ---- Page footer ---------------------------------------------------------
st.divider()
st.caption(
    "Built to demonstrate that any dataset can be understood in seconds. "
    "**Try it with your own CSV** — upload one from the sidebar. "
    "Code on [GitHub](https://github.com/jd1234567890/portfolio)."
)
