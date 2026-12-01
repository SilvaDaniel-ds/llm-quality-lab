import unittest
from unittest.mock import patch

from data_source import load_pairs, message_text, parse_rows


class TestDataSource(unittest.TestCase):
    def test_message_text(self):
        messages = [
            {"role": "user", "content": "A question"},
            {"role": "assistant", "content": "An answer"},
        ]
        self.assertEqual(message_text(messages, "assistant"), "An answer")

    def test_english_rows(self):
        payload = {"rows": [{"row_idx": 3, "row": {
            "prompt": "What is Python?",
            "chosen": [{"role": "assistant", "content": "A programming language."}],
            "rejected": [{"role": "assistant", "content": "A fruit."}],
        }}]}
        result = parse_rows(payload, "English · UltraFeedback")
        self.assertEqual(result[0]["row_id"], 3)
        self.assertEqual(result[0]["chosen"], "A programming language.")

    def test_portuguese_rows(self):
        payload = {"rows": [{"row_idx": 2, "row": {
            "prompt": [{"role": "user", "content": "Olá"}],
            "chosen": [{"role": "assistant", "content": "Oi!"}],
            "rejected": [{"role": "assistant", "content": "Talvez."}],
        }}]}
        self.assertEqual(parse_rows(payload, "Portuguese · GigaVerbo")[0]["prompt"], "Olá")

    def test_invalid_rows_are_skipped(self):
        self.assertEqual(parse_rows({"rows": [{"row_idx": 1, "row": {}}]}, "English · UltraFeedback"), [])

    @patch("data_source.requests.get")
    def test_load_pairs_uses_dataset_api(self, get):
        get.return_value.json.return_value = {"rows": []}
        self.assertEqual(load_pairs("English · UltraFeedback", 0, 5), [])
        self.assertEqual(get.call_args.kwargs["params"]["length"], 5)

    def test_bad_range_is_rejected(self):
        with self.assertRaises(ValueError):
            load_pairs("English · UltraFeedback", -1, 10)


if __name__ == "__main__":
    unittest.main()
