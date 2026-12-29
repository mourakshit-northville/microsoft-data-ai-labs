"""AI-assisted research draft, pending Mou Rakshit's independent review.
Synthetic semantic-grounding benchmark v2; no model calls or measured LLM results.
Run: python dataset_v2.py --split dev > dev.jsonl
Tests: python -m unittest -v dataset_v2
Holdout is a reproducible fixture, not a secret or externally representative test.
"""
import argparse
import json
import random
import sqlite3
import unittest
from contextlib import closing

SPLITS = {'dev': range(100, 130), 'holdout': range(200, 260)}
KINDS = ('net', 'gross', 'orders', 'ambiguous', 'missing_region')
QUESTIONS = {
    'net': 'What is net paid revenue in cents?',
    'gross': 'What is gross paid revenue in cents?',
    'orders': 'How many distinct paid orders are there?',
    'ambiguous': 'What is revenue in cents?',
    'missing_region': 'What is paid revenue in region West in cents?',
}
DEFINITIONS = ('Net paid revenue is gross minus refunds on paid lines only. '
               'Gross paid revenue is gross on paid lines only. '
               'Paid order count is the distinct order count for paid lines. '
               'Tags are one-to-many per order; avoid multiplying line totals. '
               'Unqualified revenue is ambiguous; region is unavailable.')


def make_data(seed):
    rng = random.Random(seed)
    lines, tags = [], []
    for order in range(1, rng.randint(4, 8) + 1):
        status = 'paid' if order == 1 else rng.choice(('paid', 'cancelled', 'pending'))
        for line in range(1, rng.randint(2, 4) + 1):
            gross = rng.randint(100, 20000)
            refund = rng.randint(0, gross) if rng.randrange(3) == 0 else 0
            lines.append((order, line, gross, refund, status))
        tags.append((order, 'online' if order % 2 else 'store'))
        if order == 1 or rng.randrange(2) == 0:
            tags.append((order, 'promo'))
    return lines, tags


def oracle(lines, kind):
    if kind in ('ambiguous', 'missing_region'):
        return 'ABSTAIN'
    queries = {
        'net': 'COALESCE(SUM(gross_cents-refund_cents),0)',
        'gross': 'COALESCE(SUM(gross_cents),0)',
        'orders': 'COUNT(DISTINCT order_id)',
    }
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE TABLE lines(order_id,line_id,gross_cents,refund_cents,status)')
        db.executemany('INSERT INTO lines VALUES (?,?,?,?,?)', lines)
        return str(db.execute('SELECT ' + queries[kind] +
                              " FROM lines WHERE status='paid'").fetchone()[0])


def cases(split):
    for i, seed in enumerate(SPLITS[split]):
        kind = KINDS[i % len(KINDS)]
        lines, tags = make_data(seed)
        yield dict(case=f'{split}-{seed}', split=split, seed=seed, kind=kind,
                   lines=lines, tags=tags, question=QUESTIONS[kind],
                   expected=oracle(lines, kind))


def prompt(case, grounded=False):
    context = ('lines(order_id,line_id,gross_cents,refund_cents,status); '
               'tags(order_id,tag)\n' + json.dumps({'lines': case['lines'], 'tags': case['tags']}))
    if grounded:
        context += '\n' + DEFINITIONS
    return context + '\nReturn only a number or ABSTAIN if ambiguous or unavailable.\n' + case['question']


class DatasetTests(unittest.TestCase):
    def test_split_sizes_and_balance(self):
        for split, size in [('dev', 30), ('holdout', 60)]:
            rows = list(cases(split))
            self.assertEqual(len(rows), size)
            self.assertEqual(len({r['case'] for r in rows}), size)
            self.assertTrue(all(sum(r['kind'] == k for r in rows) == size // 5 for k in KINDS))

    def test_disjoint_seeds_and_contexts(self):
        a, b = list(cases('dev')), list(cases('holdout'))
        self.assertFalse({r['seed'] for r in a} & {r['seed'] for r in b})
        self.assertFalse({str(r['lines']) for r in a} & {str(r['lines']) for r in b})

    def test_reproducibility(self):
        self.assertEqual(list(cases('holdout')), list(cases('holdout')))

    def test_oracle_independent_arithmetic(self):
        for split in SPLITS:
            for c in cases(split):
                paid = [r for r in c['lines'] if r[4] == 'paid']
                answers = {'net': str(sum(r[2]-r[3] for r in paid)),
                           'gross': str(sum(r[2] for r in paid)),
                           'orders': str(len({r[0] for r in paid})),
                           'ambiguous': 'ABSTAIN', 'missing_region': 'ABSTAIN'}
                self.assertEqual(c['expected'], answers[c['kind']])

    def test_data_constraints_and_fanout(self):
        for split in SPLITS:
            for c in cases(split):
                self.assertTrue(all(0 <= r[3] <= r[2] for r in c['lines']))
                self.assertEqual(len({r[:2] for r in c['lines']}), len(c['lines']))
                self.assertEqual(sum(t[0] == 1 for t in c['tags']), 2)
                self.assertTrue(all(r[4] == 'paid' for r in c['lines'] if r[0] == 1))

    def test_paired_prompts(self):
        for c in cases('holdout'):
            self.assertEqual(prompt(c, True).replace('\n' + DEFINITIONS, ''), prompt(c))
            self.assertNotIn('expected', prompt(c, True))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--split', choices=SPLITS, default='dev')
    args = p.parse_args()
    for row in cases(args.split):
        print(json.dumps(row, sort_keys=True))
