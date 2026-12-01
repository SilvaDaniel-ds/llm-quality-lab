# LLM Quality Lab

I work with AI response reviews, so I wanted to build a Python app around that kind of work. This project uses public data. It does not include private examples from my jobs.

**[Try the live app](https://llm-quality-lab-daniel.streamlit.app/)** · [View the source code](https://github.com/SilvaDaniel-ds/llm-quality-lab)

## What it does

- Loads real response pairs from Hugging Face.
- Shows two answers without telling you which one the dataset prefers.
- Lets you choose A, B, Tie, or Not sure and add your reason.
- Shows agreement with the public label after a review is saved.
- Lets you edit a review and export or import reviews as CSV.
- Displays simple charts using only the reviews you actually saved.

## Data

**English:** [UltraFeedback Binarized](https://huggingface.co/datasets/HuggingFaceH4/ultrafeedback_binarized), using the `train_prefs` split.

**Portuguese:** [GigaVerbo-v2 Preferences](https://huggingface.co/datasets/Polygl0t/gigaverbo-v2-preferences), using `harmless-no-reasoning`.

The published preference labels come from automated evaluation processes. They are **not** verified human ground truth. Agreement is not the same as correctness.

The app reads small batches from the [Hugging Face Dataset Viewer API](https://huggingface.co/docs/dataset-viewer/en/quick_start). It does not include copies of the datasets.

## Run locally

Install Python 3.10 or newer, then run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Run the unit tests with:

```bash
python -m unittest discover -s tests -v
```

## Files

- `app.py` — app flow and review form
- `data_source.py` — read public data
- `review_stats.py` — review totals and CSV files
- `ui_components.py` — page sections and response cards
- `theme.py` — layout and CSS
- `.streamlit/config.toml` — colors and font
- `tests/` — tests for the data and review logic

## Current limits

- Reviews are kept in the current browser session, not in a database.
- Download the CSV before closing the session. Import it later to continue.
- The charts describe your own review activity, not the quality of an entire model.
- Data loading depends on the public dataset service.

## Updates

- v0.1 — First version using a Portuguese preference dataset.
- v0.2 — Added the English dataset and improved the screen.
- v0.3 — Improved the cards and colors, added CSV import and review editing, and split the code into smaller files.

Built by Daniel Silva as an independent learning and portfolio project.
