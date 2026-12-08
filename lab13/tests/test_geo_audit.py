import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from geo_audit import read_responses, summarize

FIELDS = ["query_id", "intent", "system", "run", "status", "brand_mentioned", "brand_cited",
          "claims_true", "claims_false", "claims_unknown"]
FIXTURE = [
    ("N01", "брендовый", "Поиск_A", 1, "ok", 1, 1, 2, 0, 0),
    ("N02", "брендовый", "Поиск_A", 1, "ok", 1, 0, 1, 1, 0),
    ("I01", "информационный", "Поиск_A", 1, "ok", 0, 0, 1, 0, 1),
    ("N01", "брендовый", "Поиск_B", 1, "ok", 1, 1, 2, 0, 0),
    ("N02", "брендовый", "Поиск_B", 1, "ok", 0, 0, 1, 0, 1),
    ("I01", "информационный", "Поиск_B", 1, "unavailable", "", "", "", "", ""),
]


class AuditTests(unittest.TestCase):
    def load(self, fields=FIELDS, rows=FIXTURE):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "responses.csv"
            with file.open("w", encoding="utf-8", newline="") as output:
                writer = csv.writer(output)
                writer.writerow(fields)
                writer.writerows(rows)
            return read_responses(file)

    def test_example_has_two_totals(self):
        totals = [r for r in summarize(self.load()) if r["group"] == "ИТОГО"]
        self.assertEqual(len(totals), 2)
        self.assertEqual(totals[0]["verified_pct"], "66.7")

    def test_missing_query_id(self):
        with self.assertRaisesRegex(ValueError, "query_id"):
            self.load(FIELDS[1:], [r[1:] for r in FIXTURE])

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "дубликат"):
            self.load(rows=FIXTURE + FIXTURE[:1])

    def test_unavailable_is_attempt_only(self):
        total = next(r for r in summarize(self.load())
                     if r["system"] == "Поиск_B" and r["group"] == "ИТОГО")
        self.assertEqual((total["attempts"], total["ok"], total["mention_pct"]), (3, 2, "50.0"))

    def test_no_answers(self):
        total = next(r for r in summarize(self.load(rows=FIXTURE[-1:])) if r["group"] == "ИТОГО")
        self.assertEqual((total["mention_pct"], total["verified_pct"]), ("н/д", "н/д"))

    def test_retry_counts_towards_attempts(self):
        failures = {("N01", "Поиск_A", 1): 1, ("I01", "Поиск_B", 1): 1}
        totals = {r["system"]: r for r in summarize(self.load(), failures)
                  if r["group"] == "ИТОГО"}
        self.assertEqual((totals["Поиск_A"]["attempts"], totals["Поиск_A"]["failed_attempts"],
                          totals["Поиск_A"]["completion_pct"], totals["Поиск_A"]["not_run"]),
                         (4, 1, "75.0", 0))
        self.assertEqual(totals["Поиск_B"]["failed_attempts"], 1)


if __name__ == "__main__":
    unittest.main()
