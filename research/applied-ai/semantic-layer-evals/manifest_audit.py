"""AI-assisted draft; pending Mou Rakshit's independent review.
Audit a pre-run dry-run JSONL manifest against a live JSONL run.
Generate manifest with paired_runner.py --model MODEL --output manifest.jsonl;
use identical seed, repeats and model for the live run. Keep files local.
Usage: python manifest_audit.py manifest.jsonl run.jsonl
Tests: python -m unittest manifest_audit
Synthetic fixtures only; no measured model performance.
"""
import argparse
import json
import unittest

FIELDS = ('requested_model', 'seed', 'repeats', 'prompt_sha256', 'expected')
ARMS = {'baseline', 'grounded'}


def index(rows, mode):
    result = {}
    for row in rows:
        key = (row['case'], row['trial'], row['arm'])
        if row['mode'] != mode or row['arm'] not in ARMS:
            raise ValueError('Invalid mode or arm')
        if key in result:
            raise ValueError('Duplicate record')
        if not row['requested_model'] or not row['prompt_sha256']:
            raise ValueError('Missing model or prompt digest')
        for field in FIELDS:
            if field not in row:
                raise ValueError('Missing manifest field')
        status = row['status']
        if mode == 'dry-run' and status != 'planned':
            raise ValueError('Manifest must contain planned rows')
        if mode == 'live' and status not in {'scored', 'error'}:
            raise ValueError('Invalid live status')
        if status == 'scored':
            if type(row['correct']) is not bool or not row.get('resolved_model'):
                raise ValueError('Invalid scored response')
        elif row['correct'] is not None:
            raise ValueError('Unscored response must be null')
        result[key] = row
    return result


def audit(manifest, observed):
    expected = index(manifest, 'dry-run')
    actual = index(observed, 'live')
    if not expected:
        raise ValueError('Empty manifest')
    configs = {(r['requested_model'], r['seed'], r['repeats']) for r in expected.values()}
    if len(configs) != 1:
        raise ValueError('Mixed manifest configurations')
    model, seed, repeats = next(iter(configs))
    if type(repeats) is not int or repeats < 1:
        raise ValueError('Invalid repeats')
    cases = {k[0] for k in expected}
    if set(expected) != {(c, t, a) for c in cases for t in range(repeats) for a in ARMS}:
        raise ValueError('Manifest has incomplete pairs or trials')
    if actual.keys() - expected.keys():
        raise ValueError('Unexpected live record')
    for key, row in actual.items():
        if any(row[f] != expected[key][f] for f in FIELDS):
            raise ValueError('Live record differs from manifest')
    models = {r['resolved_model'] for r in actual.values() if r['status'] == 'scored'}
    if len(models) > 1:
        raise ValueError('Mixed resolved model versions across run')
    missing = len(expected) - len(actual)
    errors = sum(r['status'] == 'error' for r in actual.values())
    return dict(expected_records=len(expected), observed_records=len(actual),
                missing_records=missing, error_records=errors,
                fully_scored=(missing == 0 and errors == 0),
                resolved_model=next(iter(models), None))


def fixture(case='q1', arm='baseline', live=False, model='fixture-v1'):
    return dict(case=case, trial=0, arm=arm, requested_model='fixture',
                seed=42, repeats=1, prompt_sha256=case+arm, expected=10,
                mode='live' if live else 'dry-run',
                status='scored' if live else 'planned',
                correct=True if live else None, resolved_model=model if live else None)


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.m = [fixture(arm=a) for a in ARMS]
        self.r = [fixture(arm=a, live=True) for a in ARMS]

    def test_complete(self):
        self.assertTrue(audit(self.m, self.r)['fully_scored'])

    def test_missing_whole_pair(self):
        self.assertEqual(audit(self.m, [])['missing_records'], 2)

    def test_partial(self):
        self.assertFalse(audit(self.m, self.r[:1])['fully_scored'])

    def test_error(self):
        self.r[0].update(status='error', correct=None)
        self.assertEqual(audit(self.m, self.r)['error_records'], 1)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            audit(self.m, self.r + self.r[:1])

    def test_unexpected(self):
        with self.assertRaises(ValueError):
            audit(self.m, self.r + [fixture('q2', live=True)])

    def test_changed_prompt(self):
        self.r[0]['prompt_sha256'] = 'changed'
        with self.assertRaises(ValueError):
            audit(self.m, self.r)

    def test_changed_ground_truth(self):
        self.r[0]['expected'] = 99
        with self.assertRaises(ValueError):
            audit(self.m, self.r)

    def test_model_drift_across_pairs(self):
        m = self.m + [fixture('q2', a) for a in ARMS]
        r = self.r + [fixture('q2', a, True, 'fixture-v2') for a in ARMS]
        with self.assertRaises(ValueError):
            audit(m, r)

    def test_incomplete_manifest(self):
        with self.assertRaises(ValueError):
            audit(self.m[:1], [])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest')
    p.add_argument('run')
    a = p.parse_args()
    with open(a.manifest, encoding='utf-8') as m, open(a.run, encoding='utf-8') as r:
        print(json.dumps(audit((json.loads(x) for x in m if x.strip()),
                               (json.loads(x) for x in r if x.strip())), indent=2))
