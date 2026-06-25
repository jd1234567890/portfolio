"""
Home page of the data portfolio.
Streamlit serves this as the landing page; files in pages/ become sidebar items.
"""
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Jivomir Dimitrov | Data Portfolio",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css():
    """Inject light custom styling. Keep minimal — Streamlit defaults are good."""
    st.markdown(
        """
        <style>
        .hero-name { font-size: 2.6rem; font-weight: 600; margin-bottom: 0; }
        .hero-tag { font-size: 1.15rem; color: #666; margin-top: 0.2rem; margin-bottom: 1.2rem; }
        .pill {
          display: inline-block; padding: 3px 12px; margin: 2px 4px 2px 0;
          border-radius: 20px; background: #f0f2f6; font-size: 0.85rem;
        }
        .project-card {
          padding: 1rem 1.25rem; border: 1px solid #eaeaea;
          border-radius: 10px; margin-bottom: 1rem; background: #ffffff;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


load_css()

# ----------------------------------------------------------------------------
# Hero section
# ----------------------------------------------------------------------------
col_text, col_img = st.columns([3, 1])

with col_text:
    st.markdown('<div class="hero-name">Jivomir Dimitrov</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-tag">Data scientist · analyst · engineer</div>',
        unsafe_allow_html=True,
    )
    st.write(
        "MSc Applied Econometrics & Economic Modelling, Sofia University. "
        "I turn messy data into models and dashboards that actually ship. "
        "This portfolio is built end-to-end in Python with Streamlit."
    )
    st.markdown(
        "[GitHub](https://github.com/YOUR_USERNAME) · "
        "[LinkedIn](https://www.linkedin.com/in/YOUR_HANDLE) · "
        "[Email](mailto:you@example.com)"
    )

with col_img:
    avatar_path = Path("assets/profile.jpg")
    if avatar_path.exists():
        st.image(str(avatar_path), width=170)
    else:
        st.info("Add `assets/profile.jpg` for your photo here.")

st.divider()

# ----------------------------------------------------------------------------
# Skills snapshot
# ----------------------------------------------------------------------------
st.subheader("Stack")

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown("**Languages**")
    st.markdown('<span class="pill">Python</span><span class="pill">SQL</span><span class="pill">R</span>', unsafe_allow_html=True)
with c2:
    st.markdown("**Data / ML**")
    st.markdown('<span class="pill">pandas</span><span class="pill">scikit-learn</span><span class="pill">NLTK</span><span class="pill">XGBoost</span>', unsafe_allow_html=True)
with c3:
    st.markdown("**Engineering**")
    st.markdown('<span class="pill">dbt</span><span class="pill">Airflow</span><span class="pill">DuckDB</span><span class="pill">Docker</span>', unsafe_allow_html=True)
with c4:
    st.markdown("**Visualisation**")
    st.markdown('<span class="pill">Plotly</span><span class="pill">Streamlit</span><span class="pill">Tableau</span>', unsafe_allow_html=True)

st.divider()

# ----------------------------------------------------------------------------
# Featured projects
# ----------------------------------------------------------------------------
st.subheader("Featured projects")

p1, p2 = st.columns(2)

with p1:
    st.markdown(
        """
        <div class="project-card">
        <h4>🍷 Wine review NLP</h4>
        <p style="color:#555">
        Python rewrite and extension of my master's thesis (2018, originally R).
        Predicting wine scores from sommelier reviews using sentiment analysis,
        TF-IDF features and Ridge regression. Final R² ≈ 0.55 — text alone
        explains more than half of score variance.
        </p>
        <p><b>Stack:</b> pandas · NLTK · VADER · scikit-learn · Plotly</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/1_🍷_Wine_NLP.py", label="Open live demo →", icon="🍷")

with p2:
    st.markdown(
        """
        <div class="project-card">
        <h4>📈 More projects (coming soon)</h4>
        <p style="color:#555">
        Roadmap: end-to-end data engineering capstone with dbt + DuckDB,
        an interactive EDA tool for any CSV, and a deployed ML model
        behind FastAPI. New project every 4–6 weeks.
        </p>
        <p><b>Following:</b> Capstone DE · Interactive EDA · ML deployment</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.page_link("pages/3_📂_More_projects.py", label="Roadmap →", icon="📂")

st.divider()

# ----------------------------------------------------------------------------
# Quick stats / footer
# ----------------------------------------------------------------------------
m1, m2, m3, m4 = st.columns(4)
m1.metric("Years in data", "10+")
m2.metric("Languages", "3")
m3.metric("Projects shipped", "1+")
m4.metric("Coffees per day", "4")

st.caption(
    "Built with Streamlit · Code on "
    "[GitHub](https://github.com/YOUR_USERNAME/portfolio) · "
    "Deployed free on Streamlit Community Cloud."
)
