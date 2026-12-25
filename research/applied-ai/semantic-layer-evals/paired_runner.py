"""AI-assisted draft, pending Mou Rakshit's independent review.
Synthetic semantic-layer feasibility pilot; no API calls by default.
Dry run: python paired_runner.py
Tests: python -m unittest paired_runner semantic_pilot
Optional live run (billable, requires OpenAI SDK and OPENAI_API_KEY):
  python paired_runner.py --live --model YOUR_MODEL_ID --output run.jsonl
Use a pinned model where available. Keep raw output local until reviewed.
Five cases are a smoke test, not an estimate of general model accuracy.
"""
import argparse
import hashlib
import json
import random
import time
import unittest
from semantic_pilot import CASES, prompt, score


def plan(seed=42, repeats=1, max_calls=10):
    if not 1 <= repeats <= 10 or not 1 <= max_calls <= 100:
        raise ValueError('Invalid repeat or call limit')
    jobs = [(case, arm, trial) for trial in range(repeats)
            for case in CASES for arm in (False, True)]
    if len(jobs) > max_calls:
        raise ValueError('Call cap exceeded; no partial pairs')
    random.Random(seed).shuffle(jobs)
    return jobs


def execute(jobs, model, provider=None):
    for case, arm, trial in jobs:
        body = prompt(case, arm)
        row = dict(case=case[0], arm='grounded' if arm else 'baseline',
                   trial=trial, requested_model=model,
                   prompt_sha256=hashlib.sha256(body.encode()).hexdigest(),
                   expected=case[2], status='planned', correct=None)
        if provider is not None:
            start = time.monotonic()
            try:
                answer, resolved_model = provider(model, body)
                if not isinstance(answer, str) or not answer.strip():
                    raise ValueError('No usable response')
                row.update(status='scored', answer=answer,
                           resolved_model=resolved_model,
                           correct=score(answer, case[2]))
            except Exception as exc:
                row.update(status='error', error_type=type(exc).__name__)
            row['latency_ms'] = round((time.monotonic()-start)*1000)
        yield row


def openai_provider():
    from openai import OpenAI
    client = OpenAI(max_retries=0, timeout=30.0)
    def call(model, body):
        r = client.responses.create(model=model, input=body,
                                    max_output_tokens=512, store=False)
        if r.status != 'completed':
            raise ValueError('Incomplete response')
        return r.output_text, r.model
    return call


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--live', action='store_true')
    p.add_argument('--model')
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--repeats', type=int, default=1)
    p.add_argument('--max-calls', type=int, default=10)
    p.add_argument('--output')
    a = p.parse_args()
    if a.live and not (a.model and a.output):
        p.error('--live requires --model and --output')
    jobs = plan(a.seed, a.repeats, a.max_calls)
    def write_rows(out):
        provider = openai_provider() if a.live else None
        for row in execute(jobs, a.model, provider):
            row.update(seed=a.seed, repeats=a.repeats,
                       mode='live' if a.live else 'dry-run')
            print(json.dumps(row), file=out, flush=True)
    if a.output:
        with open(a.output, 'x', encoding='utf-8') as out:
            write_rows(out)
    else:
        import sys
        write_rows(sys.stdout)


class RunnerTests(unittest.TestCase):
    def test_plan_pairs(self):
        jobs = plan()
        self.assertEqual(len(jobs), 10)
        for case in CASES:
            self.assertEqual({arm for c, arm, t in jobs if c == case}, {True, False})
    def test_seed(self):
        self.assertEqual(plan(5), plan(5))
        self.assertNotEqual(plan(5), plan(6))
    def test_cap(self):
        with self.assertRaises(ValueError):
            plan(repeats=2)
    def test_dry(self):
        self.assertTrue(all(r['status']=='planned' and r['correct'] is None
                            for r in execute(plan(), None)))
    def test_fake_provider(self):
        rows = list(execute(plan(), 'fake', lambda m, p: ('16000', m)))
        self.assertEqual(sum(r['correct'] for r in rows), 2)
        self.assertTrue(all(r['status']=='scored' for r in rows))
    def test_error(self):
        def fail(m, p):
            raise RuntimeError('secret must not appear')
        rows = list(execute(plan(), 'fake', fail))
        self.assertTrue(all(r['status']=='error' and r['correct'] is None for r in rows))
        self.assertNotIn('secret', json.dumps(rows))
    def test_empty(self):
        self.assertTrue(all(r['status']=='error' for r in
                            execute(plan(), 'fake', lambda m, p: ('', m))))


if __name__ == '__main__':
    main()
