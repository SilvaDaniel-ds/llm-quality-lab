"""LLM Quality Lab — review public AI response pairs in a small web app."""

import hashlib
from datetime import datetime, timezone

import pandas as pd
import requests
import streamlit as st

from data_source import DATA_SOURCES, load_pairs, source_link
from review_stats import (
    dataset_counts, make_csv, read_csv, reason_counts, review_key, review_summary,
)
from theme import apply_theme
from ui_components import show_footer, show_header, show_response, show_section, show_text_card

st.set_page_config(page_title="LLM Quality Lab | Daniel Silva", page_icon="🔎", layout="wide")
apply_theme()


@st.cache_data(ttl=1800, show_spinner=False)
def get_rows(source, start, count):
    return load_pairs(source, start, count)


if "reviews" not in st.session_state:
    st.session_state.reviews = {}
if "editing_review" not in st.session_state:
    st.session_state.editing_review = None

with st.sidebar:
    st.header("Review settings")
    source = st.selectbox("Dataset", options=list(DATA_SOURCES))
    settings = DATA_SOURCES[source]
    st.caption(f"Language: {settings['language']}")
    start = st.number_input("Start at row", min_value=0, value=0, step=10)
    count = st.selectbox("Rows to load", [5, 10, 20], index=1)
    st.link_button("View source dataset", source_link(source), use_container_width=True)

    with st.expander("About the dataset"):
        st.write(settings["label_note"])
        st.caption("These labels are not verified human ground truth.")

    st.divider()
    st.markdown("**Keep your reviews**")
    st.caption("Reviews stay in your current session. Download a CSV to keep them.")
    upload = st.file_uploader("Import an older CSV", type=["csv"])
    if st.button("Import reviews", disabled=upload is None, use_container_width=True):
        try:
            imported, skipped = read_csv(upload.getvalue())
            st.session_state.reviews.update(imported)
            st.success(f"Imported {len(imported)} review(s). Skipped {skipped} row(s).")
        except ValueError as error:
            st.error(str(error))

show_header()
show_section("01", "Choose a response pair")

try:
    with st.spinner("Loading public data from Hugging Face..."):
        pairs = get_rows(source, int(start), int(count))
except (requests.RequestException, ValueError, KeyError, TypeError) as error:
    st.error("Could not load this batch. Try another row or check again later.")
    with st.expander("Error details"):
        st.code(str(error))
    st.stop()

if not pairs:
    st.warning("No usable pairs in this batch. Try a different start row.")
    st.stop()

labels = {f"Row {pair['row_id']}": pair for pair in pairs}
selected = st.selectbox("Record", options=list(labels), key=f"pick_{source}_{start}_{count}")
pair = labels[selected]
row_id = pair["row_id"]
record_key = review_key(settings["dataset"], settings["config"], settings["split"], row_id)
previous = st.session_state.reviews.get(record_key)

# Keep the order stable between sessions, including when CSV reviews are imported.
digest = hashlib.sha256(record_key.encode("utf-8")).digest()
source_preferred = previous["source_preferred"] if previous else ("A" if digest[0] % 2 == 0 else "B")
answer_a = pair["chosen"] if source_preferred == "A" else pair["rejected"]
answer_b = pair["chosen"] if source_preferred == "B" else pair["rejected"]

batch_keys = [review_key(settings["dataset"], settings["config"], settings["split"], r["row_id"])
              for r in pairs]
completed = sum(key in st.session_state.reviews for key in batch_keys)
st.caption(f"{completed} of {len(pairs)} records in this batch reviewed")
st.progress(completed / len(pairs))
st.caption(f"Source: {settings['dataset']}  ·  {settings['language']}  ·  Row {row_id}")

show_section("02", "Original prompt")
show_text_card(pair["prompt"], is_prompt=True)
show_section("03", "Compare the answers")
left, right = st.columns(2, gap="large")
with left:
    show_response("A", answer_a)
with right:
    show_response("B", answer_b)

show_section("04", "Your review")
editing = st.session_state.editing_review == record_key
if previous and not editing:
    st.success("This review is saved in your session.")
    st.write(f"**Your choice:** {previous['choice']}  ·  **Dataset label:** {previous['source_preferred']}")
    st.caption("A different choice does not necessarily mean your review is wrong.")
    if st.button("Edit this review"):
        st.session_state.editing_review = record_key
        st.rerun()
else:
    options = ["A", "B", "Tie", "Not sure"]
    reasons = ["Not selected", "Instruction following", "Accuracy", "Clarity",
               "Completeness", "Safety", "Tone / style", "Other"]
    with st.form(key=f"form_{record_key}"):
        choice = st.radio(
            "Which response is better?", options, horizontal=True,
            index=options.index(previous["choice"]) if previous else None,
        )
        old_reason = previous["main_reason"] if previous else ""
        reason = st.selectbox(
            "Main reason (optional)", reasons,
            index=reasons.index(old_reason) if old_reason in reasons else 0,
        )
        notes = st.text_area(
            "Notes (optional)", value=previous["notes"] if previous else "",
            placeholder="Why did you choose this response?", max_chars=2000,
        )
        submitted = st.form_submit_button("Save review", type="primary", use_container_width=True)
        if submitted:
            if choice is None:
                st.warning("Choose A, B, Tie or Not sure before saving.")
            else:
                st.session_state.reviews[record_key] = {
                    "dataset": settings["dataset"],
                    "config": settings["config"],
                    "split": settings["split"],
                    "row_id": row_id,
                    "choice": choice,
                    "source_preferred": source_preferred,
                    "matches_source": choice == source_preferred if choice in ("A", "B") else "",
                    "main_reason": "" if reason == "Not selected" else reason,
                    "notes": notes.strip(),
                    "reviewed_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                }
                st.session_state.editing_review = None
                st.rerun()

show_section("05", "Session results")
reviews = list(st.session_state.reviews.values())
summary = review_summary(reviews)
a, b, c = st.columns(3)
a.metric("Saved reviews", summary["saved"])
b.metric("A/B decisions", summary["decided"])
c.metric("Agreement with labels", f"{summary['agreement_percent']}%" if summary["decided"] else "—")
st.caption("Agreement compares your A/B choices with published labels. It is not an accuracy score.")

if reviews:
    if summary["decided"] < 10:
        st.info("Small sample: review more pairs before drawing conclusions.")
    left_chart, right_chart = st.columns(2)
    with left_chart:
        st.markdown("**Reasons selected**")
        reasons_used = reason_counts(reviews)
        if reasons_used:
            data = pd.DataFrame(list(reasons_used.items()), columns=["Reason", "Reviews"])
            st.bar_chart(data.set_index("Reason"), horizontal=True, height=230)
        else:
            st.caption("Add a main reason to see this chart.")
    with right_chart:
        st.markdown("**Reviews by dataset**")
        datasets_used = dataset_counts(reviews)
        data = pd.DataFrame(list(datasets_used.items()), columns=["Dataset", "Reviews"])
        st.bar_chart(data.set_index("Dataset"), horizontal=True, height=230)

    with st.expander("Saved review history"):
        st.dataframe(reviews, use_container_width=True, hide_index=True)
    st.download_button(
        "Download reviews (CSV)", data=make_csv(reviews),
        file_name="llm_quality_reviews.csv", mime="text/csv", use_container_width=True,
    )
else:
    st.info("Your real review results will appear here after the first saved decision.")

with st.expander("How this project works"):
    st.write(
        "This app reads public response pairs and hides the original preference until "
        "you save your own choice. The published labels came from automated evaluation, "
        "not verified human answers. Your reviews stay in this session unless you "
        "download the CSV. You can import it later to continue."
    )
show_footer()
