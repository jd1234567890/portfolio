"""
Wine NLP project page.

Interactive showcase of the master's thesis Python rewrite:
- live filtering of the dataset
- on-the-fly sentiment scoring of user-pasted text
- model results + interpretation
"""
import sys
from pathlib import Path

# Allow `from utils import ...` when Streamlit launches from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from utils.wine_analysis import (
    load_wine_data,
    ensure_nltk_data,
    clean_tokens,
    bigram_sentiment,
)

st.set_page_config(page_title="Wine NLP", page_icon="🍷", layout="wide")

st.title("🍷 Wine review NLP")
st.caption(
    "Python rewrite of my master's thesis — predicting wine scores "
    "from sommelier reviews using sentiment analysis + TF-IDF."
)


# ----------------------------------------------------------------------------
# Data loading — cached so filters feel instant
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading wine reviews…")
def get_data():
    # Try full dataset first (local dev), fall back to sample (live site)
    full_path = Path("data/winemag-data-130k-v2.csv")
    sample_path = Path("data/winemag-sample.csv")
    
    if full_path.exists():
        return load_wine_data(full_path)
    elif sample_path.exists():
        return load_wine_data(sample_path)
    else:
        return None

@st.cache_resource(show_spinner="Setting up sentiment tools…")
def setup_nltk():
    ensure_nltk_data()
    return True


setup_nltk()
df = get_data()

if df is None:
    st.warning(
        "**Data file not found.**\n\n"
        "To run locally: download `winemag-data-130k-v2.csv` from "
        "[Kaggle](https://www.kaggle.com/datasets/zynicide/wine-reviews) "
        "and place it in the `data/` folder."
    )
    st.stop()


# ----------------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------------
with st.sidebar:
    st.header("Filters")
    country = st.selectbox(
        "Country", ["All"] + sorted(df["country"].dropna().unique().tolist())
    )
    score_lo, score_hi = st.slider("Score range", 80, 100, (80, 100))
    price_max = st.number_input("Max price (USD)", 5, 3500, 500, step=25)

filt = df.copy()
if country != "All":
    filt = filt[filt["country"] == country]
filt = filt[filt["points"].between(score_lo, score_hi)]
filt = filt[filt["price"] <= price_max]


# ----------------------------------------------------------------------------
# Top metrics row
# ----------------------------------------------------------------------------
m1, m2, m3, m4 = st.columns(4)
m1.metric("Reviews", f"{len(filt):,}")
m2.metric("Mean score", f"{filt['points'].mean():.1f}" if len(filt) else "—")
m3.metric("Median price", f"${filt['price'].median():.0f}" if len(filt) else "—")
m4.metric("Countries", filt["country"].nunique())

if len(filt) < 10:
    st.warning("Not enough data — relax the filters.")
    st.stop()

st.divider()


# ----------------------------------------------------------------------------
# Tabbed content
# ----------------------------------------------------------------------------
tab_overview, tab_words, tab_sentiment, tab_model = st.tabs(
    ["Overview", "Top words", "Try sentiment", "Model results"]
)

with tab_overview:
    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(
            filt, x="points", nbins=21, color_discrete_sequence=["#378ADD"],
            title="Score distribution",
        )
        fig.update_layout(showlegend=False, bargap=0.05)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        score_stats = filt.groupby("points").agg(
            mean_price=("price", "mean"),
            count=("price", "count"),
        ).reset_index()
        fig = px.scatter(
            score_stats, x="points", y="mean_price", size="count",
            title="Mean price by score (size = # of wines)",
            labels={"mean_price": "Mean price (USD)", "points": "Score"},
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top wine-producing countries in selection")
    top_countries = (
        filt["country"].value_counts().head(10).reset_index()
    )
    top_countries.columns = ["country", "count"]
    fig = px.bar(
        top_countries, x="count", y="country", orientation="h",
        color="count", color_continuous_scale="Viridis",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)


with tab_words:
    @st.cache_data(show_spinner="Tokenizing reviews…")
    def get_top_words(sample_descs: tuple[str, ...], n: int = 30):
        from collections import Counter
        all_tokens: list[str] = []
        for d in sample_descs:
            all_tokens.extend(clean_tokens(d))
        return Counter(all_tokens).most_common(n)

    sample = filt["description"].sample(min(len(filt), 8000), random_state=42)
    top = get_top_words(tuple(sample.tolist()), n=30)
    top_df = pd.DataFrame(top, columns=["word", "count"])

    fig = px.bar(
        top_df.head(20), x="count", y="word", orientation="h",
        color="count", color_continuous_scale="Tealgrn",
        title="Top 20 words (stop words removed)",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Domain stop words like *wine*, *flavor*, *palate* are removed in "
        "addition to standard English stop words."
    )


with tab_sentiment:
    st.markdown(
        """
        Paste a wine review (or anything wine-flavoured) and see three sentiment
        scores side by side: **VADER**, **Bing Liu (unigram)**, and **bigram-corrected**.
        The bigram version flips the sign on negated words — *"not complex"* becomes
        negative instead of positive.
        """
    )

    default_review = (
        "A bright, complex red opens with notes of dark cherry, "
        "tobacco and savory herbs. Beautifully structured with fine tannins, "
        "fresh acidity and a long, elegant finish."
    )
    text = st.text_area("Wine review:", default_review, height=130)

    if st.button("Analyse sentiment", type="primary"):
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        from utils.wine_analysis import bing_counts

        sia = SentimentIntensityAnalyzer()
        vader = sia.polarity_scores(text)
        toks = clean_tokens(text)
        p, n, net = bing_counts(toks)
        bigram = bigram_sentiment(text)

        r1, r2, r3 = st.columns(3)
        with r1:
            st.metric(
                "VADER compound", f"{vader['compound']:+.3f}",
                help="-1 (most negative) to +1 (most positive). "
                     "Handles intensifiers and basic negation.",
            )
        with r2:
            st.metric(
                "Bing Liu (unigram)", f"{net:+d}",
                delta=f"{p} positive, {n} negative",
                help="Simple count of positive minus negative words. "
                     "Ignores negation.",
            )
        with r3:
            st.metric(
                "Bigram-corrected", f"{bigram:+d}",
                delta=f"vs unigram: {bigram - net:+d}",
                help="Same lexicon, but flips sign when a negator ('not', 'no') "
                     "precedes the word.",
            )

        with st.expander("See the tokens after cleaning"):
            st.write(toks)


with tab_model:
    st.subheader("Model results (full 120k dataset)")
    st.markdown(
        "Three regression models trained on TF-IDF features + numeric "
        "features (word count, lexical diversity, log price). 80/20 train/test split."
    )

    results = pd.DataFrame(
        {
            "Model": ["Baseline (predict mean)", "Ridge regression", "XGBoost (LSA features)"],
            "R²": [0.00, 0.52, 0.55],
            "RMSE": [3.04, 2.10, 2.05],
            "Notes": [
                "Score variance to beat",
                "Sparse linear, strong baseline for text",
                "Slightly stronger but harder to interpret",
            ],
        }
    )
    st.dataframe(results, hide_index=True, use_container_width=True)

    st.info(
        "**Conclusion:** Text features alone explain ~55% of score variance — "
        "rejects the null hypothesis. Sommelier reviews carry substantial "
        "signal about wine quality even before considering price."
    )

    st.subheader("Top words driving score")
    drivers = pd.DataFrame(
        {
            "Increases score": ["complex", "elegant", "layered", "structured", "precise",
                                "refined", "concentrated", "harmonious", "polished", "vibrant"],
            "Decreases score": ["simple", "thin", "watery", "harsh", "flat",
                                "bitter", "sour", "rough", "unbalanced", "lean"],
        }
    )
    st.dataframe(drivers, hide_index=True, use_container_width=True)

    st.caption(
        "From Ridge regression coefficients. Words are not absolutely positive/"
        "negative — *lean* can be a virtue in Chardonnay but a flaw in Cabernet."
    )

st.divider()
st.markdown(
    "**Code:** [notebook](https://github.com/YOUR_USERNAME/portfolio/blob/main/notebooks/wine_nlp_analysis.ipynb) · "
    "[Streamlit page](https://github.com/YOUR_USERNAME/portfolio/blob/main/pages/1_🍷_Wine_NLP.py) · "
    "[utility module](https://github.com/YOUR_USERNAME/portfolio/blob/main/utils/wine_analysis.py)"
)
