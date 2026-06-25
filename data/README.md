# Data folder

The wine reviews CSV is too large to commit to GitHub and isn't required
to view this repo's code. To run the notebook or Streamlit app locally:

1. Download the dataset from Kaggle:
   <https://www.kaggle.com/datasets/zynicide/wine-reviews>

2. Place `winemag-data-130k-v2.csv` directly in this folder. The
   notebook and Streamlit app both expect that exact filename.

3. The file is ignored by git (see `../.gitignore`) — you don't need
   to do anything else.

When the app is deployed to Streamlit Cloud and the CSV is absent,
the Wine NLP page will show a friendly message instead of crashing.
