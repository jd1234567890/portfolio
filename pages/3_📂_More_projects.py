"""More projects — roadmap + placeholders."""
import streamlit as st

st.set_page_config(page_title="More projects", page_icon="📂", layout="wide")

st.title("📂 More projects")
st.caption(
    "Roadmap of upcoming portfolio projects. The wine NLP project ships first; "
    "these follow at ~1 every 4–6 weeks."
)

st.divider()

projects = [
    {
        "icon": "🏗️",
        "title": "End-to-end data engineering capstone",
        "status": "Planned · Q3",
        "description": (
            "Build the full modern data stack on a single laptop: ingest from a "
            "public API, land in DuckDB, transform with dbt, schedule with Prefect, "
            "expose with Metabase. Everything open source, everything reproducible."
        ),
        "stack": ["DuckDB", "dbt", "Prefect", "Metabase", "Python"],
    },
    {
        "icon": "🔍",
        "title": "Interactive EDA tool",
        "status": "Planned · Q3",
        "description": (
            "Drag-and-drop any CSV and get instant EDA: distributions, missing values, "
            "outliers, correlations, and a downloadable HTML report. Powered by "
            "ydata-profiling and a thin Streamlit wrapper."
        ),
        "stack": ["Streamlit", "pandas", "ydata-profiling", "Plotly"],
    },
    {
        "icon": "🚀",
        "title": "ML model deployment with FastAPI",
        "status": "Planned · Q4",
        "description": (
            "Take the wine score predictor from this site, wrap it in FastAPI, "
            "containerize it with Docker, deploy to Fly.io free tier. "
            "Write the deployment from scratch to demonstrate the full ML lifecycle."
        ),
        "stack": ["FastAPI", "Docker", "Fly.io", "scikit-learn", "Pydantic"],
    },
]

for p in projects:
    with st.container(border=True):
        c1, c2 = st.columns([1, 6])
        with c1:
            st.markdown(f"<h1 style='margin:0'>{p['icon']}</h1>", unsafe_allow_html=True)
        with c2:
            st.markdown(f"### {p['title']}")
            st.caption(p["status"])
            st.write(p["description"])
            st.write(" · ".join(f"`{s}`" for s in p["stack"]))
    st.write("")

st.divider()
st.info(
    "Want to follow along? Star the "
    "[repo on GitHub](https://github.com/YOUR_USERNAME/portfolio) — "
    "every commit is a step closer to one of these shipping."
)
