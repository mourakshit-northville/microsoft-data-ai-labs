"""AI-assisted draft; pending independent review by Mou Rakshit.
Use only after manifest audit. One independent pair per case for inference.
Synthetic examples and tests are not model performance results.
"""
import math
import unittest


def analyze(both_correct, grounded_only, baseline_only, both_wrong, planned):
    """Complete-case delta, missing-data bounds and conditional exact test.

    The exact McNemar p-value assumes independent pairs and exchangeability
    under the null. Do not count repeated trials of a case as independent.
    Bounds allow every missing pair a difference anywhere in [-1, 1].
    """
    counts = (both_correct, grounded_only, baseline_only, both_wrong, planned)
    if any(type(x) is not int or x < 0 for x in counts):
        raise ValueError('Counts must be nonnegative integers')
    n = sum(counts[:4])
    if not planned or n > planned:
        raise ValueError('Invalid planned count')
    missing = planned - n
    delta_sum = grounded_only - baseline_only
    d = grounded_only + baseline_only
    p = None
    if n and not missing:
        p = min(1.0, 2 * sum(math.comb(d, k) for k in
                range(min(grounded_only, baseline_only) + 1)) / (2 ** d))
    return dict(complete_pairs=n, missing_pairs=missing,
                complete_case_delta=delta_sum / n if n else None,
                planned_delta_bounds=[(delta_sum-missing)/planned,
                                      (delta_sum+missing)/planned],
                exact_mcnemar_p=p)


class Tests(unittest.TestCase):
    def test_complete(self):
        r = analyze(2, 3, 1, 4, 10)
        self.assertAlmostEqual(r['complete_case_delta'], .2)
        self.assertEqual(r['planned_delta_bounds'], [.2, .2])
        self.assertEqual(r['exact_mcnemar_p'], .625)

    def test_missing(self):
        r = analyze(2, 3, 1, 2, 10)
        self.assertEqual(r['planned_delta_bounds'], [0, .4])
        self.assertIsNone(r['exact_mcnemar_p'])

    def test_empty(self):
        r = analyze(0, 0, 0, 0, 5)
        self.assertEqual(r['planned_delta_bounds'], [-1, 1])
        self.assertIsNone(r['complete_case_delta'])

    def test_no_discordance(self):
        self.assertEqual(analyze(3, 0, 0, 2, 5)['exact_mcnemar_p'], 1)

    def test_one_sided_discordance(self):
        self.assertEqual(analyze(0, 6, 0, 0, 6)['exact_mcnemar_p'], .03125)

    def test_negative_effect(self):
        self.assertEqual(analyze(0, 0, 4, 0, 5)['planned_delta_bounds'], [-1, -.6])

    def test_invalid(self):
        for args in [(0, 0, 0, 0, 0), (2, 0, 0, 0, 1),
                     (-1, 0, 0, 0, 1), (True, 0, 0, 0, 1)]:
            with self.assertRaises(ValueError):
                analyze(*args)


if __name__ == '__main__':
    unittest.main()
