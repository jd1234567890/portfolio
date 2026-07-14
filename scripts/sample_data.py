"""Sample the wine dataset for the live Streamlit demo."""
import sys
from pathlib import Path

import pandas as pd

SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
FULL_CSV = PROJECT_ROOT / "data" / "winemag-data-130k-v2.csv"
SAMPLE_CSV = PROJECT_ROOT / "data" / "winemag-sample.csv"
SAMPLE_SIZE = 5000


def main():
    if not FULL_CSV.exists():
        print(f"ERROR: {FULL_CSV} not found.")
        sys.exit(1)

    print(f"Loading full dataset from {FULL_CSV}...")
    df = pd.read_csv(FULL_CSV, index_col=0)
    print(f"  Original: {len(df):,} rows")

    df = df.dropna(subset=["description", "points", "price", "country"])
    print(f"  After dropna: {len(df):,} rows")

    top_countries = df["country"].value_counts().head(15).index.tolist()
    df_top = df[df["country"].isin(top_countries)].copy()
    print(f"  Filtered to top 15 countries: {len(df_top):,} rows")

    frac = SAMPLE_SIZE / len(df_top)
    sample = (
        df_top.groupby("country", group_keys=False)
        .apply(lambda g: g.sample(frac=frac, random_state=42))
    )

    if len(sample) > SAMPLE_SIZE:
        sample = sample.sample(n=SAMPLE_SIZE, random_state=42)

    print(f"  Sampled: {len(sample):,} rows")
    print(f"  Countries: {sample['country'].nunique()}")

    sample.to_csv(SAMPLE_CSV)
    size_mb = SAMPLE_CSV.stat().st_size / 1_048_576
    print(f"\nSaved: {SAMPLE_CSV} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()