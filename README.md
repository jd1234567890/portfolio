# Data Portfolio

[![Streamlit](https://img.shields.io/badge/Live-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://YOUR-APP-NAME.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)](https://www.python.org)

Multi-page data portfolio built entirely in Python with
[Streamlit](https://streamlit.io). One repo, one deploy, one URL.

**Live site:** <https://YOUR-APP-NAME.streamlit.app>

---

## What's inside

| Page | What it shows |
|------|---------------|
| **Home** | Hero, stack, featured projects |
| **🍷 Wine NLP** | Interactive demo of my MSc thesis Python rewrite — sentiment analysis + score prediction over 120k wine reviews |
| **👋 About** | Background, story, CV download |
| **📂 More projects** | Roadmap of upcoming work |

---

## Featured project — wine review NLP

Replicating and extending my 2018 master's thesis (originally in R) in
modern Python. Predicting wine scores from sommelier reviews using:

- **Tokenization & cleaning** — NLTK + domain-specific stop word list
- **Sentiment analysis** — VADER, Bing Liu opinion lexicon, bigram-corrected
- **TF-IDF features** — unigrams + bigrams, 5000 features
- **Models** — Ridge regression (R² ≈ 0.52), XGBoost (R² ≈ 0.55)
- **Interpretation** — coefficient ranking + SHAP values

Headline finding: text alone explains more than half of wine score
variance, supporting the thesis hypothesis with 7 years of new
methodology.

The full analysis is in [`notebooks/wine_nlp_analysis.ipynb`](notebooks/wine_nlp_analysis.ipynb).

---

## Project structure

```
portfolio/
├── Home.py                        # Landing page (Streamlit entry point)
├── pages/                         # Each .py becomes a sidebar nav item
│   ├── 1_🍷_Wine_NLP.py
│   ├── 2_👋_About.py
│   └── 3_📂_More_projects.py
├── notebooks/
│   └── wine_nlp_analysis.ipynb    # The lab — full analysis with prose
├── utils/
│   └── wine_analysis.py           # Shared logic for notebook AND app
├── data/                          # Local datasets (gitignored)
├── models/                        # Saved sklearn models (gitignored)
├── assets/                        # Profile photo, CV PDF
├── .streamlit/config.toml         # Theme config
├── requirements.txt
└── README.md
```

---

## Run locally

```bash
git clone https://github.com/YOUR_USERNAME/portfolio.git
cd portfolio

python -m venv venv
source venv/bin/activate                  # macOS/Linux
# venv\Scripts\activate                     # Windows

pip install -r requirements.txt

streamlit run Home.py
```

The site opens at <http://localhost:8501>.

To run the notebook too, download the wine reviews CSV from
[Kaggle](https://www.kaggle.com/datasets/zynicide/wine-reviews) and
place it at `data/winemag-data-130k-v2.csv`.

---

## Deploy your own copy

This site auto-deploys from GitHub to Streamlit Community Cloud.

1. Fork or clone this repo
2. Sign in at <https://share.streamlit.io> with GitHub
3. Click **New app** → point at your fork → main file: `Home.py`
4. Click **Deploy** — your URL is live in ~90 seconds
5. Every `git push` from now on triggers a redeploy

---

## Tech stack

- **Front-end:** Streamlit (no HTML/CSS/JS written from scratch)
- **Data:** pandas, NumPy, SciPy
- **NLP:** NLTK, vaderSentiment
- **ML:** scikit-learn (TF-IDF, Ridge, RandomForest), XGBoost
- **Viz:** Plotly, matplotlib, seaborn
- **Hosting:** Streamlit Community Cloud (free tier)

---

## License

Code: MIT. Use any part of this as a template for your own portfolio.

Built by [Jivomir Dimitrov](https://www.linkedin.com/in/YOUR_HANDLE).
