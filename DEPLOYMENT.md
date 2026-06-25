# Deployment guide

How to take this folder from your laptop to a live website that
recruiters can visit. ~30 minutes start to finish.

---

## Prerequisites (5 minutes)

1. **Python 3.11+** — check with `python --version`
2. **Git** — check with `git --version`
3. **A GitHub account** — free at <https://github.com/signup>
4. **VS Code** (recommended) — free at <https://code.visualstudio.com>

---

## Step 1 — Test the site locally (5 minutes)

Open a terminal in the project folder and run:

```bash
python -m venv venv
source venv/bin/activate          # macOS/Linux
# venv\Scripts\activate             # Windows

pip install -r requirements.txt

streamlit run Home.py
```

A browser tab opens at <http://localhost:8501>. Click through every
page in the sidebar. Two things will be empty until you fix them:

- Home page hero — no profile picture (`assets/profile.jpg` missing)
- About page — no CV download (`assets/cv.pdf` missing)

Both are optional, but adding them makes the portfolio much stronger.

The Wine NLP page will show "Data file not found" — also fine. The page
gracefully tells visitors how to get the dataset.

Stop the server with **Ctrl+C**.

---

## Step 2 — Personalise (10 minutes)

Search and replace these placeholders across the project:

| Find | Replace with |
|------|--------------|
| `YOUR_USERNAME` | Your GitHub username |
| `YOUR_HANDLE` | Your LinkedIn handle |
| `you@example.com` | Your email |
| `YOUR-APP-NAME` | The Streamlit subdomain you'll pick in step 5 |
| `[Your Name]` (in notebook) | Your actual name |

VS Code does this fast: **Ctrl+Shift+H** → find and replace across all files.

Also edit:

- `Home.py` — tweak the hero copy and stats to match you
- `pages/2_👋_About.py` — update the timeline and "what I'm working on"
- `README.md` — same

Drop your photo in `assets/profile.jpg` and CV in `assets/cv.pdf`.

---

## Step 3 — Add the wine data, run the notebook (5 minutes, optional)

Only do this if you want to actually run the notebook locally:

1. Download `winemag-data-130k-v2.csv` from
   <https://www.kaggle.com/datasets/zynicide/wine-reviews>
2. Place it in `data/winemag-data-130k-v2.csv`
3. Open `notebooks/wine_nlp_analysis.ipynb` in VS Code
4. Click **Select Kernel** (top right) → pick your `venv` Python
5. Run all cells with **Run All** at the top

The notebook will execute end-to-end in ~2 minutes. Save a fully-run
version so the outputs appear on GitHub.

⚠️ **Do not commit the CSV** — it's in `.gitignore` already.

---

## Step 4 — Push to GitHub (5 minutes)

```bash
git init
git add .
git status                    # verify no CSV, no venv/, no .pyc files
git commit -m "Initial portfolio site"
```

Now create the repo on GitHub:

1. Go to <https://github.com/new>
2. Name: `portfolio` (or anything you want)
3. **Public** (required for free Streamlit Cloud)
4. **Do not** initialise with README — you already have one
5. Click **Create repository**

GitHub will show you the connect commands. Run them:

```bash
git remote add origin https://github.com/YOUR_USERNAME/portfolio.git
git branch -M main
git push -u origin main
```

Refresh the GitHub page — your code is up. The README renders nicely.

---

## Step 5 — Deploy to Streamlit Cloud (5 minutes)

1. Go to <https://share.streamlit.io>
2. Sign in with GitHub → authorise Streamlit Cloud to read your repos
3. Click **New app**
4. Fill in the form:
   - **Repository:** `YOUR_USERNAME/portfolio`
   - **Branch:** `main`
   - **Main file path:** `Home.py`
   - **App URL (custom subdomain):** pick something like `jivomir-portfolio`
5. Click **Deploy**

You'll see build logs in real time. ~90 seconds later, your live site
is at:

```
https://YOUR-APP-NAME.streamlit.app
```

Go back and update `README.md` with this URL, then commit and push.
The site auto-redeploys on every push from now on.

---

## Step 6 — Share it

- Update your LinkedIn headline to mention "data portfolio: YOUR-APP-NAME.streamlit.app"
- Add the URL to your CV
- Post on LinkedIn with a screenshot of the Wine NLP page
- Pin the GitHub repo to your profile (Profile → Customize pins)

---

## Optional — custom domain (€10/year)

The default `*.streamlit.app` URL is fine for most purposes, but a
custom domain looks more professional on a CV.

1. Buy a domain on **Cloudflare Registrar** or **Namecheap** (~€10/yr)
   - Suggestion: `yourname.dev`, `yourname.io`, `yourname.app`
2. In Cloudflare DNS, add a CNAME pointing to your `streamlit.app` URL
3. In Streamlit Cloud → app settings → custom domain → add yours
4. Wait 10 minutes for DNS propagation

---

## Troubleshooting

**Build fails on Streamlit Cloud with "ModuleNotFoundError"**
→ A package is missing from `requirements.txt`. Add it, push, redeploy.

**Wine NLP page shows "Data file not found" on the live site**
→ Expected. The CSV isn't committed (too big). The page handles this
gracefully. To enable it on the live site, host the CSV somewhere (e.g.
GitHub Releases) and load it from a URL in `utils/wine_analysis.py`.

**Site loads but the sidebar nav is missing**
→ Make sure your page files are inside the `pages/` folder and start
with a digit (Streamlit uses this for sort order).

**Emojis in filenames don't work on Windows**
→ Rename `pages/1_🍷_Wine_NLP.py` to `pages/1_Wine_NLP.py` etc. and
update any `st.page_link` calls in `Home.py` to match.

**Streamlit asks for permission to write to disk**
→ Don't grant it. Use `@st.cache_data` to keep things in memory only.

---

## Maintenance cadence

- **Weekly:** check the live site still works (links, charts render)
- **Monthly:** add or update one project
- **Quarterly:** bump pinned package versions in `requirements.txt`
- **Always:** every new commit triggers a free redeploy

That's it. You now have a live, self-hosted, fully-Python data
portfolio with a serious headline project. Total cost: €0.
