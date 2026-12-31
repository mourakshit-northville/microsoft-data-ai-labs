"""AI-assisted draft; pending independent review. No live experiment results.
Run tests: python -m unittest -v expanded_execute expanded_plan dataset_v2
Live dev only: python expanded_execute.py dev.jsonl results.jsonl --live --max-calls 60
Requires OpenAI SDK, API key, real model ID in a freshly generated manifest, and budget approval.
Never use fixture manifests for paid calls. No retries or automatic resumption.
"""
import argparse
import json
import time
import unittest
from types import SimpleNamespace
from dataset_v2 import cases, prompt
from expanded_plan import plan, grade


def validate(rows, cap):
    if not rows or type(cap) is not int or len(rows) > cap:
        raise ValueError('Empty manifest or exceeded request cap')
    first = rows[0]
    expected = plan(first['split'], first['requested_model'], first['seed'], cap)
    if rows != expected:
        raise ValueError('Manifest differs from regenerated frozen plan')
    return first['split'], first['requested_model']


def execute(rows, provider, cap, *, simulated=True):
    split, model = validate(rows, cap)
    if not simulated and (split != 'dev' or model.startswith('fixture')):
        raise ValueError('Live execution requires development split and real model ID')
    lookup = {c['case']: c for c in cases(split)}
    for r in rows:
        body = prompt(lookup[r['case']], r['arm'] == 'grounded')
        start = time.monotonic()
        result = dict(r, mode='simulated' if simulated else 'live', status='error',
                      correct=None, response=None, actual_model=None, error=None)
        try:
            response = provider(model, body)
            result.update(actual_model=response.model, response=response.output_text)
            if not isinstance(response.model, str) or not response.model:
                raise ValueError('Missing actual model version')
            result.update(correct=grade(response.output_text, r['expected']), status='ok')
        except Exception as exc:
            result['error'] = type(exc).__name__
        result['latency_ms'] = round((time.monotonic() - start)*1000, 3)
        yield result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest')
    p.add_argument('output')
    p.add_argument('--live', action='store_true', required=True)
    p.add_argument('--max-calls', type=int, required=True)
    a = p.parse_args()
    with open(a.manifest, encoding='utf-8') as f:
        rows = [json.loads(line) for line in f]
    split, model = validate(rows, a.max_calls)
    if split != 'dev' or model.startswith('fixture'):
        p.error('Live execution requires development split and real model ID')
    from openai import OpenAI
    client = OpenAI(max_retries=0, timeout=60)
    with open(a.output, 'x', encoding='utf-8') as out:
        for r in execute(rows, lambda m, b: client.responses.create(model=m, input=b),
                         a.max_calls, simulated=False):
            print(json.dumps(r, sort_keys=True), file=out, flush=True)


class ExecuteTests(unittest.TestCase):
    def setUp(self):
        self.rows = plan('dev', 'fixture', max_calls=60)

    def test_simulated_full_run(self):
        seen = []
        def provider(model, body):
            seen.append(body)
            self.assertEqual(model, 'fixture')
            return SimpleNamespace(model='fixture-version', output_text='ABSTAIN')
        result = list(execute(self.rows, provider, 60))
        self.assertEqual(len(seen), 60)
        self.assertEqual(sum(r['correct'] for r in result), 24)
        self.assertTrue(all(r['mode']=='simulated' for r in result))

    def test_tamper_before_provider(self):
        self.rows[-1]['expected'] = 'BAD'
        with self.assertRaises(ValueError):
            list(execute(self.rows, self.fail, 60))

    def test_missing_before_provider(self):
        with self.assertRaises(ValueError):
            list(execute(self.rows[:-1], self.fail, 60))

    def test_cap_before_provider(self):
        with self.assertRaises(ValueError):
            list(execute(self.rows, self.fail, 59))

    def test_live_guards(self):
        for rows, cap in [(self.rows, 60), (plan('holdout', 'real', max_calls=120), 120)]:
            with self.assertRaises(ValueError):
                list(execute(rows, self.fail, cap, simulated=False))

    def test_failure_no_retry(self):
        seen = []
        def fail(model, body):
            seen.append(body)
            raise RuntimeError('private error detail')
        result = list(execute(self.rows, fail, 60))
        self.assertEqual(len(seen), 60)
        self.assertTrue(all(r['status']=='error' and r['correct'] is None and
                            r['error']=='RuntimeError' for r in result))

    def test_empty_response(self):
        result = list(execute(self.rows, lambda m,b: SimpleNamespace(model='fixture', output_text=''), 60))
        self.assertTrue(all(r['correct'] is None for r in result))


if __name__ == '__main__':
    main()
