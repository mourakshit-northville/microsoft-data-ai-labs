"""AI-assisted draft; pending independent review by Mou Rakshit.
Summarize paired_runner JSONL without treating planned/error rows as failures.
Run: python paired_summary.py run.jsonl
Tests: python -m unittest paired_summary
Synthetic unit fixtures are not measured model performance.
"""
import argparse
import json
import unittest
from collections import defaultdict


def summarize(rows):
    pairs = defaultdict(dict)
    configs = set()
    for row in rows:
        arm, status = row['arm'], row['status']
        if arm not in ('baseline', 'grounded'):
            raise ValueError('Unknown arm')
        if status not in ('planned', 'error', 'scored'):
            raise ValueError('Unknown status')
        if status == 'scored' and type(row['correct']) is not bool:
            raise ValueError('Scored result must be boolean')
        if status != 'scored' and row['correct'] is not None:
            raise ValueError('Unscored result must be null')
        configs.add((row['mode'], row['requested_model'], row['seed'], row['repeats']))
        pair = pairs[row['case'], row['trial']]
        if arm in pair:
            raise ValueError('Duplicate arm in pair')
        pair[arm] = row
    if len(configs) > 1:
        raise ValueError('Mixed run configurations')
    out = dict(total_pairs=len(pairs), complete_pairs=0, missing_arm_pairs=0,
               unscored_pairs=0, model_mismatch_pairs=0, both_correct=0,
               both_wrong=0, grounded_only=0, baseline_only=0)
    for pair in pairs.values():
        if len(pair) != 2:
            out['missing_arm_pairs'] += 1
            continue
        a, b = pair['baseline'], pair['grounded']
        if a['status'] != 'scored' or b['status'] != 'scored':
            out['unscored_pairs'] += 1
            continue
        if not a.get('resolved_model') or a.get('resolved_model') != b.get('resolved_model'):
            out['model_mismatch_pairs'] += 1
            continue
        out['complete_pairs'] += 1
        key = {(True, True): 'both_correct', (False, False): 'both_wrong',
               (False, True): 'grounded_only', (True, False): 'baseline_only'}
        out[key[a['correct'], b['correct']]] += 1
    n = out['complete_pairs']
    out['paired_accuracy_delta'] = (out['grounded_only'] - out['baseline_only']) / n if n else None
    return out


def fixture(arm, correct, case='q1', status='scored', model='fake'):
    return dict(case=case, trial=0, arm=arm, status=status, correct=correct,
                requested_model='fake', resolved_model=model, mode='synthetic',
                seed=42, repeats=1)


class SummaryTests(unittest.TestCase):
    def test_delta(self):
        rows = [fixture('baseline', False), fixture('grounded', True),
                fixture('baseline', True, 'q2'), fixture('grounded', True, 'q2')]
        self.assertEqual(summarize(rows)['paired_accuracy_delta'], 0.5)

    def test_missing(self):
        r = summarize([fixture('baseline', True)])
        self.assertEqual(r['missing_arm_pairs'], 1)
        self.assertIsNone(r['paired_accuracy_delta'])

    def test_error(self):
        r = summarize([fixture('baseline', True), fixture('grounded', None, status='error')])
        self.assertEqual(r['unscored_pairs'], 1)
        self.assertEqual(r['complete_pairs'], 0)

    def test_planned(self):
        rows = [fixture(a, None, status='planned') for a in ('baseline', 'grounded')]
        self.assertIsNone(summarize(rows)['paired_accuracy_delta'])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            summarize([fixture('baseline', True)] * 2)

    def test_mixed_config(self):
        rows = [fixture('baseline', True), fixture('grounded', True)]
        rows[1]['seed'] = 43
        with self.assertRaises(ValueError):
            summarize(rows)

    def test_model_mismatch(self):
        rows = [fixture('baseline', True), fixture('grounded', True, model='other')]
        self.assertEqual(summarize(rows)['model_mismatch_pairs'], 1)

    def test_bad_score(self):
        with self.assertRaises(ValueError):
            summarize([fixture('baseline', 1)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    args = parser.parse_args()
    with open(args.input, encoding='utf-8') as f:
        print(json.dumps(summarize(json.loads(line) for line in f if line.strip()), indent=2))
