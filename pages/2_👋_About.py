"""About page — story, background, CV download."""
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="About", page_icon="👋", layout="wide")

st.title("👋 About me")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(
        """
        I'm a data professional based in Sofia, Bulgaria, with a master's
        degree in Applied Econometrics and Economic Modelling from
        Sofia University "St. Kliment Ohridski".

        My academic background is in **statistics and econometrics**, which
        means I approach data problems with two habits that go together
        less often than you'd expect:

        - **Quantify uncertainty.** Every number on a dashboard has a
          confidence interval whether you draw it or not.
        - **Ship something.** Beautiful notebooks that nobody runs help
          nobody. The deliverable is the model, the dashboard, or the
          decision — not the analysis itself.

        ### What I'm working on now

        Rebuilding my master's thesis in modern Python. The original was
        an R-based text analysis of 120k wine reviews. The Python rewrite
        adds proper ML evaluation, an interactive demo, and a deployed
        Streamlit app — which is what you're looking at right now.

        ### What I'm looking for

        Roles where I can combine statistical rigour with engineering
        execution — data science, analytics engineering, or ML engineering
        positions where the work actually reaches production.
        """
    )

with col2:
    cv_path = Path("assets/cv.pdf")
    if cv_path.exists():
        with cv_path.open("rb") as f:
            st.download_button(
                "📄 Download CV (PDF)",
                data=f.read(),
                file_name="jivomir-dimitrov-cv.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
    else:
        st.info("Add your CV at `assets/cv.pdf` to enable the download.")

    st.markdown("---")
    st.markdown(
        """
        ### Quick links

        - [GitHub](https://github.com/YOUR_USERNAME)
        - [LinkedIn](https://www.linkedin.com/in/YOUR_HANDLE)
        - [Email](mailto:you@example.com)

        ### This site

        - Built in Python with Streamlit
        - Hosted free on Streamlit Cloud
        - Source on
          [GitHub](https://github.com/YOUR_USERNAME/portfolio)
        """
    )

st.divider()

st.subheader("Timeline")

events = [
    ("2018", "MSc Applied Econometrics & Economic Modelling — Sofia University"),
    ("2018", "Master's thesis: *Analysing wine reviews using text analysis* (in R)"),
    ("…",    "Industry experience — add your real history here"),
    ("2025", "Python rewrite of the thesis + this portfolio site"),
]
for year, ev in events:
    c1, c2 = st.columns([1, 8])
    c1.markdown(f"**{year}**")
    c2.markdown(ev)
