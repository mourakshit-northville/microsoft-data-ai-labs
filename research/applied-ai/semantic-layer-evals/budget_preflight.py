"""AI-assisted draft, 2027-01-01; independent review pending.
Offline protocol: validate frozen dev manifest, reserve a conservative input
allowance per request and an explicit output cap, then check a caller-supplied
price schedule and budget. Estimates only; no provider calls or live evidence.
Test: python -m unittest -v budget_preflight expanded_execute expanded_plan dataset_v2
"""
from decimal import Decimal, InvalidOperation
import unittest
from dataset_v2 import cases, prompt
from expanded_execute import validate
from expanded_plan import plan


def money(value):
    try:
        d = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError('Invalid monetary value') from exc
    if not d.is_finite() or d < 0:
        raise ValueError('Expected finite nonnegative monetary value')
    return d


def preflight(rows, *, cap, output_tokens, overhead, input_per_million,
              output_per_million, budget):
    split, model = validate(rows, cap)
    if split != 'dev':
        raise ValueError('Development only')
    if type(output_tokens) is not int or output_tokens <= 0:
        raise ValueError('Positive integer output cap required')
    if type(overhead) is not int or overhead < 0:
        raise ValueError('Nonnegative integer overhead required')
    ri, ro, limit = map(money, (input_per_million, output_per_million, budget))
    lookup = {c['case']: c for c in cases(split)}
    inputs = sum(len(prompt(lookup[r['case']], r['arm']=='grounded').encode('utf-8'))
                 + overhead for r in rows)
    outputs = len(rows) * output_tokens
    estimate = (inputs * ri + outputs * ro) / Decimal(1000000)
    return dict(model=model, calls=len(rows), input_allowance=inputs,
                output_allowance=outputs, estimated_usd=str(estimate),
                budget_usd=str(limit), within_estimate=estimate <= limit,
                mode='offline-estimate')


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.rows = plan('dev', 'fixture', max_calls=60)
        self.kw = dict(cap=60, output_tokens=64, overhead=128,
                       input_per_million='2', output_per_million='8', budget='1')

    def test_allowance_and_cost(self):
        r = preflight(self.rows, **self.kw)
        self.assertEqual(r['calls'], 60)
        self.assertEqual(r['output_allowance'], 3840)
        self.assertEqual(Decimal(r['estimated_usd']),
                         (Decimal(r['input_allowance'])*2+Decimal(3840)*8)/1000000)
        self.assertEqual(r['mode'], 'offline-estimate')

    def test_budget_rejection(self):
        self.kw['budget'] = '0'
        self.assertFalse(preflight(self.rows, **self.kw)['within_estimate'])

    def test_invalid_price(self):
        for price in ('NaN', '-1', 'Infinity', 'invalid'):
            self.kw['input_per_million'] = price
            with self.assertRaises(ValueError):
                preflight(self.rows, **self.kw)

    def test_invalid_output(self):
        for n in (0, True, -1):
            self.kw['output_tokens'] = n
            with self.assertRaises(ValueError):
                preflight(self.rows, **self.kw)

    def test_tampering(self):
        self.rows[0]['expected'] = 'changed'
        with self.assertRaises(ValueError):
            preflight(self.rows, **self.kw)

    def test_holdout_rejected(self):
        self.kw['cap'] = 120
        with self.assertRaises(ValueError):
            preflight(plan('holdout', 'fixture', max_calls=120), **self.kw)
