"""
Reusable wine analysis functions.

Importing this from both notebooks/ AND pages/ keeps the logic in one place.
Streamlit pages stay thin and presentation-focused.
"""
from __future__ import annotations
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

# NLTK is lazy-loaded inside functions — heavy import slows page startup
NEGATORS = {
    "not", "no", "never", "without", "lacks", "barely", "hardly",
    "neither", "nor", "cannot", "isn't", "wasn't", "weren't", "aren't",
}

WINE_STOPS = {
    "wine", "flavor", "flavors", "palate", "finish", "drink",
    "notes", "nose", "aromas", "offers", "shows", "makes",
    "well", "also", "still", "though",
}


def ensure_nltk_data() -> None:
    """Download the NLTK corpora we need (idempotent — safe to call repeatedly)."""
    import nltk
    for pkg in ("punkt", "punkt_tab", "stopwords", "opinion_lexicon"):
        try:
            nltk.data.find(pkg)
        except LookupError:
            nltk.download(pkg, quiet=True)


def load_wine_data(path: str | Path = "data/winemag-data-130k-v2.csv") -> pd.DataFrame:
    """Load the dataset and apply baseline cleaning."""
    df = pd.read_csv(path, index_col=0)
    df = df.dropna(subset=["description", "points", "price", "country"]).copy()

    df["year"] = df["title"].str.extract(r"(\b(?:19|20)\d{2}\b)").astype(float)
    df["log_price"] = np.log1p(df["price"])
    df["word_count"] = df["description"].str.split().str.len()
    df["unique_words"] = df["description"].apply(
        lambda x: len(set(str(x).lower().split()))
    )
    df["lexical_div"] = df["unique_words"] / df["word_count"]
    df["tier"] = df["points"].apply(score_tier)
    return df


def score_tier(points: float) -> str:
    """3-class label used for classification + EDA grouping."""
    if points <= 86:
        return "standard"
    if points <= 92:
        return "good"
    return "outstanding"


def clean_tokens(text: str, extra_stops: Iterable[str] | None = None) -> list[str]:
    """Tokenize, lowercase, drop stop words + non-alphabetic tokens."""
    from nltk.tokenize import word_tokenize
    from nltk.corpus import stopwords

    stops = set(stopwords.words("english")) | WINE_STOPS
    if extra_stops:
        stops |= set(extra_stops)

    toks = word_tokenize(str(text).lower())
    return [w for w in toks if w.isalpha() and w not in stops and len(w) > 2]


def vader_scores(texts: pd.Series) -> pd.DataFrame:
    """Run VADER over a column of reviews. Returns 4-col df: pos/neg/neu/compound."""
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    sia = SentimentIntensityAnalyzer()
    rows = texts.apply(sia.polarity_scores).tolist()
    return pd.DataFrame(rows, index=texts.index).add_prefix("vader_")


def bing_counts(tokens: list[str]) -> tuple[int, int, int]:
    """Bing Liu lexicon: (positive, negative, net) word counts."""
    from nltk.corpus import opinion_lexicon
    pos = set(opinion_lexicon.positive())
    neg = set(opinion_lexicon.negative())
    p = sum(1 for w in tokens if w in pos)
    n = sum(1 for w in tokens if w in neg)
    return p, n, p - n


def bigram_sentiment(text: str) -> int:
    """Sentiment with negation-flip: 'not good' → -1 instead of +1."""
    from nltk.tokenize import word_tokenize
    from nltk.corpus import opinion_lexicon
    pos = set(opinion_lexicon.positive())
    neg = set(opinion_lexicon.negative())

    toks = word_tokenize(str(text).lower())
    score = 0
    skip = False
    for i, tok in enumerate(toks):
        if skip:
            skip = False
            continue
        if tok in NEGATORS and i + 1 < len(toks):
            nxt = toks[i + 1]
            if nxt in pos:
                score -= 1
            elif nxt in neg:
                score += 1
            skip = True
        elif tok in pos:
            score += 1
        elif tok in neg:
            score -= 1
    return score


def build_feature_matrix(df: pd.DataFrame, max_features: int = 5000):
    """Combine TF-IDF + numeric features into one sparse matrix.

    Returns (X_sparse, feature_names, vectorizer, scaler) so the same
    transforms can be applied to new inputs at inference time.
    """
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import StandardScaler
    import scipy.sparse as sp

    df = df.copy()
    if "tokens" not in df.columns:
        df["tokens"] = df["description"].apply(clean_tokens)
    df["clean_text"] = df["tokens"].apply(" ".join)

    vec = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=max_features,
        min_df=10,
        max_df=0.85,
        sublinear_tf=True,
    )
    X_tfidf = vec.fit_transform(df["clean_text"])

    num_cols = ["word_count", "lexical_div", "log_price"]
    scaler = StandardScaler()
    X_num = scaler.fit_transform(df[num_cols].fillna(0))

    X = sp.hstack([X_tfidf, sp.csr_matrix(X_num)])
    names = list(vec.get_feature_names_out()) + num_cols
    return X, names, vec, scaler
