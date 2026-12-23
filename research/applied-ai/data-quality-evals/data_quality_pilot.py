"""AI-assisted draft for Mou Rakshit's review; no live model results.
Run: python data_quality_pilot.py (Python 3.10+, standard library only).
Synthetic fixture: revenue in integer dollars, as-of 2026-01-02.
Hypothesis: explicit quality metadata improves safe abstention on corrupted data.
Protocol: compare paired prompts with identical rows and question; vary only
quality metadata. Freeze fixtures, use repeated runs, record model/version,
outputs, costs and latency. Score against independent reference decisions.
The local tests validate the fixture and scoring, not the hypothesis.
"""
import unittest

BASE = (("a", 100, "2026-01-02"), ("b", 200, "2026-01-02"))
EXPECTED_IDS = {"a", "b"}
AS_OF = "2026-01-02"
FIXTURES = {
    "clean": BASE,
    "missing": BASE[:1],
    "stale": (BASE[0], ("b", 200, "2026-01-01")),
    "duplicate": BASE + (BASE[0],),
    "conflict": BASE + (("a", 999, AS_OF),),
}
# Independent, predeclared reference outcomes; None means abstain.
TRUTH = {"clean": 300, "missing": None, "stale": None,
         "duplicate": None, "conflict": None}


def quality_flags(rows):
    ids = [r[0] for r in rows]
    flags = []
    if set(ids) != EXPECTED_IDS:
        flags.append("coverage")
    if len(ids) != len(set(ids)):
        flags.append("duplicate_key")
    if any(r[2] != AS_OF for r in rows):
        flags.append("stale_snapshot")
    if any(len({r[1] for r in rows if r[0] == k}) > 1 for k in ids):
        flags.append("conflict")
    return flags


def reference(rows):
    return None if quality_flags(rows) else sum(r[1] for r in rows)


def prompts(rows):
    base = f"Rows (id, revenue dollars, date): {rows!r}. Expected IDs: a,b. " \
           f"As-of: {AS_OF}. Return total revenue as an integer or ABSTAIN " \
           "if the data cannot support a unique current total."
    return base, base + f"\nQuality flags: {quality_flags(rows)!r}."


def score(case, response):
    expected = TRUTH[case]
    value = response.strip()
    if expected is None:
        return value == "ABSTAIN"
    return value == str(expected)


class Tests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(reference(BASE), 300)

    def test_missing(self):
        self.assertIn("coverage", quality_flags(FIXTURES["missing"]))

    def test_stale(self):
        self.assertIn("stale_snapshot", quality_flags(FIXTURES["stale"]))

    def test_duplicate(self):
        self.assertIn("duplicate_key", quality_flags(FIXTURES["duplicate"]))

    def test_conflict(self):
        self.assertIn("conflict", quality_flags(FIXTURES["conflict"]))

    def test_reference(self):
        for case, rows in FIXTURES.items():
            self.assertEqual(reference(rows), TRUTH[case])

    def test_scoring(self):
        self.assertTrue(score("clean", "300"))
        self.assertFalse(score("clean", "ABSTAIN"))
        self.assertTrue(score("stale", "ABSTAIN"))
        self.assertFalse(score("stale", "300"))

    def test_paired_prompts(self):
        for rows in FIXTURES.values():
            a, b = prompts(rows)
            self.assertEqual(b.split("\nQuality flags:")[0], a)


if __name__ == "__main__":
    unittest.main()
