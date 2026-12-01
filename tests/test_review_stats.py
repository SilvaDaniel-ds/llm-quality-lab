import unittest

from review_stats import (
    dataset_counts, make_csv, read_csv, reason_counts, review_key, review_summary,
)


def sample_review(choice="A", label="A", notes="Useful answer"):
    return {
        "dataset": "HuggingFaceH4/ultrafeedback_binarized",
        "config": "default", "split": "train_prefs", "row_id": 4,
        "choice": choice, "source_preferred": label,
        "matches_source": choice == label if choice in ("A", "B") else "",
        "main_reason": "Clarity", "notes": notes,
        "reviewed_at_utc": "2026-11-30T12:00:00+00:00",
    }


class TestReviewStats(unittest.TestCase):
    def test_no_reviews(self):
        self.assertIsNone(review_summary([])["agreement_percent"])

    def test_agreement(self):
        result = review_summary([sample_review("A", "A"), sample_review("B", "A")])
        self.assertEqual(result["agreement_percent"], 50.0)

    def test_tie_not_counted_as_decision(self):
        result = review_summary([sample_review("Tie", "A")])
        self.assertEqual(result["saved"], 1)
        self.assertEqual(result["decided"], 0)

    def test_reason_and_dataset_counts(self):
        rows = [sample_review(), sample_review()]
        self.assertEqual(reason_counts(rows)["Clarity"], 2)
        self.assertEqual(dataset_counts(rows)["ultrafeedback_binarized"], 2)

    def test_export_import_round_trip(self):
        original = sample_review()
        found, skipped = read_csv(make_csv([original]).encode())
        key = review_key(original["dataset"], original["config"], original["split"], 4)
        self.assertEqual(skipped, 0)
        self.assertEqual(found[key]["choice"], "A")

    def test_csv_formula_protection(self):
        row = sample_review(notes="=SUM(1,2)")
        content = make_csv([row])
        self.assertIn("'=SUM(1,2)", content)
        restored, _ = read_csv(content.encode())
        self.assertEqual(next(iter(restored.values()))["notes"], "=SUM(1,2)")

    def test_older_export_without_config(self):
        data = ("dataset,split,row_id,choice,source_preferred,notes\n"
                "HuggingFaceH4/ultrafeedback_binarized,train_prefs,5,B,A,Old review\n")
        restored, skipped = read_csv(data.encode())
        self.assertEqual((len(restored), skipped), (1, 0))

    def test_bad_csv_is_rejected(self):
        with self.assertRaises(ValueError):
            read_csv(b"wrong,columns\nhi,there\n")

    def test_invalid_choice_is_skipped(self):
        exported = make_csv([sample_review()]).replace(",A,A,", ",X,A,")
        reviews, skipped = read_csv(exported.encode())
        self.assertEqual((len(reviews), skipped), (0, 1))


if __name__ == "__main__":
    unittest.main()
