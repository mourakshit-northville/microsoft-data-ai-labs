"""AI-assisted draft; pending Mou Rakshit's independent review.
Protocol: freeze separate dev/holdout manifests before model calls; one pair
per case; exact string scoring after whitespace stripping; report missing pairs.
Generate offline only: python expanded_plan.py --split dev --model MODEL --max-calls 60 --output dev.jsonl
Holdout requires 120 planned requests. No provider invocation or measured results.
Tests: python -m unittest -v expanded_plan dataset_v2
"""
import argparse
import hashlib
import json
import random
import unittest
from dataset_v2 import cases, prompt, SPLITS


def plan(split, model, seed=42, max_calls=0):
    if split not in SPLITS or not isinstance(model, str) or not model.strip():
        raise ValueError('Specify a split and model identifier')
    data = list(cases(split))
    if type(max_calls) is not int or not 2 * len(data) <= max_calls <= 180:
        raise ValueError('Explicit cap must cover all pairs, at most 180')
    rows = []
    for c in data:
        for arm in ('baseline', 'grounded'):
            body = prompt(c, arm == 'grounded')
            rows.append(dict(case=c['case'], trial=0, arm=arm, split=split,
                             kind=c['kind'], seed=seed, repeats=1,
                             requested_model=model, prompt_sha256=hashlib.sha256(body.encode()).hexdigest(),
                             expected=c['expected'], mode='dry-run', status='planned', correct=None))
    random.Random(seed).shuffle(rows)
    return rows


def grade(answer, expected):
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError('Missing answer; record as error, not incorrect')
    return answer.strip() == expected


class PlanTests(unittest.TestCase):
    def test_full_splits(self):
        for split, n in [('dev', 30), ('holdout', 60)]:
            rows = plan(split, 'fixture', max_calls=2*n)
            self.assertEqual(len(rows), 2*n)
            for c in cases(split):
                pair = [r for r in rows if r['case'] == c['case']]
                self.assertEqual({r['arm'] for r in pair}, {'baseline', 'grounded'})
                self.assertTrue(all(r['expected'] == c['expected'] for r in pair))
    def test_prompt_hash(self):
        lookup = {c['case']: c for c in cases('holdout')}
        for r in plan('holdout', 'fixture', max_calls=120):
            self.assertEqual(r['prompt_sha256'], hashlib.sha256(prompt(lookup[r['case']], r['arm']=='grounded').encode()).hexdigest())
    def test_cap(self):
        for cap in (0, 59, 181, True):
            with self.assertRaises(ValueError):
                plan('dev', 'fixture', max_calls=cap)
    def test_reproducibility(self):
        self.assertEqual(plan('dev', 'fixture', 42, 60), plan('dev', 'fixture', 42, 60))
        self.assertNotEqual(plan('dev', 'fixture', 42, 60), plan('dev', 'fixture', 43, 60))
    def test_no_measured_results(self):
        self.assertTrue(all(r['mode']=='dry-run' and r['status']=='planned' and r['correct'] is None for r in plan('dev', 'fixture', max_calls=60)))
    def test_grade(self):
        self.assertTrue(grade(' 42\n', '42'))
        self.assertTrue(grade('ABSTAIN', 'ABSTAIN'))
        self.assertFalse(grade('42 cents', '42'))
        with self.assertRaises(ValueError):
            grade('', '42')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--split', choices=SPLITS, required=True)
    p.add_argument('--model', required=True)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--max-calls', type=int, required=True)
    p.add_argument('--output', required=True)
    a = p.parse_args()
    rows = plan(a.split, a.model, a.seed, a.max_calls)
    with open(a.output, 'x', encoding='utf-8') as out:
        for r in rows:
            print(json.dumps(r, sort_keys=True), file=out)
