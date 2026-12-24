"""AI-assisted research draft for Mou Rakshit; pending independent review.
Synthetic deterministic workflow simulation, not an LLM experiment.
Run: python reliability_pilot.py -v
"""
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    name: str
    faults: tuple = ()


# Frozen pilot fixtures. Faults occur on successive tool attempts.
CASES = (
    Case("clean"),
    Case("transient", ("before_write",)),
    Case("lost_ack", ("after_write",)),
    Case("malformed", ("malformed",)),
    Case("persistent", ("before_write",) * 3),
    Case("restart", ("after_write", "before_write")),
)


def simulate(case, protected):
    """Two-step order workflow: validate input then persist a synthetic order.

    Both arms have three attempts. Protected arm validates acknowledgements
    and reuses an idempotency key across retries. The ledger models durable
    storage; no actual process restart or external side effect is performed.
    """
    ledger = []
    completed = False
    attempts = 0
    for i in range(3):
        attempts += 1
        fault = case.faults[i] if i < len(case.faults) else None
        if fault == "before_write":
            continue
        if not protected or "order-001" not in ledger:
            ledger.append("order-001")
        if fault == "after_write":
            continue
        ack = {} if fault == "malformed" else {"order_id": "order-001"}
        if protected and ack.get("order_id") != "order-001":
            continue
        completed = True
        break
    return {
        "reported_complete": completed,
        "correct_completion": completed and len(ledger) == 1,
        "duplicate_writes": max(0, len(ledger) - 1),
        "attempts": attempts,
        "manual_reconciliation": not completed,
    }


def evaluate(protected):
    rows = [simulate(case, protected) for case in CASES]
    return {
        "cases": len(rows),
        "correct_completions": sum(r["correct_completion"] for r in rows),
        "duplicate_writes": sum(r["duplicate_writes"] for r in rows),
        "attempts": sum(r["attempts"] for r in rows),
        "manual_reconciliations": sum(r["manual_reconciliation"] for r in rows),
    }


class PilotTests(unittest.TestCase):
    def test_clean(self):
        for arm in (False, True):
            self.assertTrue(simulate(CASES[0], arm)["correct_completion"])

    def test_transient(self):
        for arm in (False, True):
            self.assertEqual(simulate(CASES[1], arm)["attempts"], 2)

    def test_lost_ack_duplicates_in_baseline(self):
        self.assertEqual(simulate(CASES[2], False)["duplicate_writes"], 1)

    def test_lost_ack_protected(self):
        self.assertTrue(simulate(CASES[2], True)["correct_completion"])

    def test_malformed_ack_retried(self):
        self.assertEqual(simulate(CASES[3], True)["attempts"], 2)

    def test_retry_budget(self):
        for arm in (False, True):
            row = simulate(CASES[4], arm)
            self.assertEqual(row["attempts"], 3)
            self.assertTrue(row["manual_reconciliation"])

    def test_interrupted_retry_sequence(self):
        self.assertTrue(simulate(CASES[5], True)["correct_completion"])
        self.assertFalse(simulate(CASES[5], False)["correct_completion"])

    def test_aggregate(self):
        self.assertEqual(evaluate(False), dict(cases=6, correct_completions=3,
            duplicate_writes=2, attempts=12, manual_reconciliations=1))
        self.assertEqual(evaluate(True), dict(cases=6, correct_completions=5,
            duplicate_writes=0, attempts=13, manual_reconciliations=1))


if __name__ == "__main__":
    unittest.main()
