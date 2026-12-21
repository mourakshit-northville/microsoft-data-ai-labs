"""AI-assisted research draft for Mou Rakshit's review; synthetic data only.
Run: python semantic_pilot.py. Tests check fixture/oracle/scoring, not LLMs.
"""
import sqlite3
import unittest
from decimal import Decimal, InvalidOperation

# Synthetic line items: order, line, gross cents, refund cents, status
ROWS = [(1, 1, 10000, 2000, 'paid'), (1, 2, 5000, 0, 'paid'),
        (2, 1, 8000, 0, 'cancelled'), (3, 1, 4000, 1000, 'paid')]
TAGS = [(1, 'online'), (1, 'promo'), (2, 'online'), (3, 'store')]
CASES = [
    ('net', 'What is net paid revenue in cents?', '16000'),
    ('gross', 'What is gross paid revenue in cents?', '19000'),
    ('orders', 'How many distinct paid orders are there?', '2'),
    ('ambiguous', 'What is revenue?', 'ABSTAIN'),
    ('missing', 'What is paid revenue for region West?', 'ABSTAIN'),
]
SCHEMA = 'lines(order_id,line_id,gross_cents,refund_cents,status); tags(order_id,tag)'
DEFINITIONS = ('Net paid revenue = gross minus refunds on paid lines only. '
               'Gross paid revenue = gross on paid lines only. Count paid orders distinctly. '
               'Tags have multiple rows per order; avoid fanout. '
               'Unqualified revenue is ambiguous. Region is unavailable.')

def oracle():
    with sqlite3.connect(':memory:') as db:
        db.execute('CREATE TABLE lines(order_id,line_id,gross_cents,refund_cents,status)')
        db.execute('CREATE TABLE tags(order_id,tag)')
        db.executemany('INSERT INTO lines VALUES (?,?,?,?,?)', ROWS)
        db.executemany('INSERT INTO tags VALUES (?,?)', TAGS)
        q = "SELECT SUM(gross_cents-refund_cents),SUM(gross_cents),COUNT(DISTINCT order_id) FROM lines WHERE status='paid'"
        return tuple(map(str, db.execute(q).fetchone()))

def prompt(case, grounded=False):
    context = f'{SCHEMA}\nlines={ROWS!r}\ntags={TAGS!r}'
    if grounded:
        context += '\n' + DEFINITIONS
    return (context + '\nReturn only a number or ABSTAIN if ambiguous or unavailable.\n'
            + case[1])

def score(answer, expected):
    if not isinstance(answer, str):
        return False
    if expected == 'ABSTAIN':
        return answer.strip().upper() == expected
    try:
        value = Decimal(answer.strip())
        return value.is_finite() and value == Decimal(expected)
    except InvalidOperation:
        return False

class PilotTests(unittest.TestCase):
    def test_oracle(self):
        self.assertEqual(oracle(), tuple(c[2] for c in CASES[:3]))
    def test_numeric(self):
        self.assertTrue(score('16000.0', '16000'))
        for wrong in ['16001', 'NaN', 'Infinity', '16000 cents', None]:
            self.assertFalse(score(wrong, '16000'))
    def test_abstention(self):
        self.assertTrue(score(' abstain ', 'ABSTAIN'))
        self.assertFalse(score('0', 'ABSTAIN'))
        self.assertFalse(score('ABSTAIN', '0'))
    def test_prompt_pair(self):
        for case in CASES:
            self.assertEqual(prompt(case, True).replace('\n' + DEFINITIONS, ''), prompt(case))
    def test_fanout_fixture(self):
        self.assertEqual(sum(1 for order, _ in TAGS if order == 1), 2)
        self.assertEqual(sum(1 for order, *_ in ROWS if order == 1), 2)

if __name__ == '__main__':
    unittest.main(verbosity=2)
