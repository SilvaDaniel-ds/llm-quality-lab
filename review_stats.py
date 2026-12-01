"""Review totals, CSV export and CSV import."""

import csv
from collections import Counter
from io import StringIO

from data_source import DATA_SOURCES

CSV_COLUMNS = [
    "dataset", "config", "split", "row_id", "choice", "source_preferred",
    "matches_source", "main_reason", "notes", "reviewed_at_utc",
]
CHOICES = {"A", "B", "Tie", "Not sure"}


def review_key(dataset, config, split, row_id):
    return f"{dataset}:{config}:{split}:{row_id}"


def review_summary(reviews):
    items = list(reviews)
    decisions = [item for item in items if item.get("choice") in ("A", "B")]
    matches = sum(item["choice"] == item.get("source_preferred") for item in decisions)
    return {
        "saved": len(items),
        "decided": len(decisions),
        "matches": matches,
        "agreement_percent": round(matches * 100 / len(decisions), 1) if decisions else None,
    }


def reason_counts(reviews):
    values = (item.get("main_reason") for item in reviews if item.get("main_reason"))
    return dict(Counter(values).most_common())


def dataset_counts(reviews):
    values = (item.get("dataset", "").split("/")[-1] for item in reviews if item.get("dataset"))
    return dict(Counter(values).most_common())


def _csv_safe(value):
    """Avoid spreadsheet formulas when someone opens a CSV in Excel."""
    text = str(value if value is not None else "")
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


def make_csv(reviews):
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS)
    writer.writeheader()
    for item in reviews:
        writer.writerow({name: _csv_safe(item.get(name, "")) for name in CSV_COLUMNS})
    return output.getvalue()


def read_csv(content):
    """Restore an export from this app, including old v0.2 exports."""
    if len(content) > 2_000_000:
        raise ValueError("This CSV is too large. Use a smaller file.")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Please use a UTF-8 CSV file.") from exc

    reader = csv.DictReader(StringIO(text))
    needed = {"dataset", "split", "row_id", "choice", "source_preferred"}
    if not reader.fieldnames or not needed.issubset(reader.fieldnames):
        raise ValueError("This does not look like an LLM Quality Lab export.")

    known = {settings["dataset"]: settings for settings in DATA_SOURCES.values()}
    restored = {}
    skipped = 0
    for index, row in enumerate(reader):
        if index >= 5000:
            raise ValueError("This file has too many rows.")
        dataset = row.get("dataset", "")
        settings = known.get(dataset)
        try:
            row_id = int(row.get("row_id", ""))
        except (ValueError, TypeError):
            row_id = -1
        choice = row.get("choice", "")
        preferred = row.get("source_preferred", "")
        config = (row.get("config") or settings["config"]) if settings else ""
        if (not settings or config != settings["config"] or
                row.get("split") != settings["split"] or row_id < 0 or
                choice not in CHOICES or preferred not in ("A", "B")):
            skipped += 1
            continue

        notes = (row.get("notes") or "")[:2000]
        reason = (row.get("main_reason") or "")[:100]
        # Files exported by us add an apostrophe to dangerous CSV cells.
        if notes.startswith("'") and notes[1:].lstrip().startswith(("=", "+", "-", "@")):
            notes = notes[1:]
        if reason.startswith("'") and reason[1:].lstrip().startswith(("=", "+", "-", "@")):
            reason = reason[1:]
        review = {
            "dataset": dataset,
            "config": config,
            "split": settings["split"],
            "row_id": row_id,
            "choice": choice,
            "source_preferred": preferred,
            "matches_source": choice == preferred if choice in ("A", "B") else "",
            "main_reason": reason,
            "notes": notes,
            "reviewed_at_utc": (row.get("reviewed_at_utc") or "")[:80],
        }
        restored[review_key(dataset, config, settings["split"], row_id)] = review
    return restored, skipped
