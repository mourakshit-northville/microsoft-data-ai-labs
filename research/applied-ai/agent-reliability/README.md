# Which controls improve multi-step agent reliability?

Status: proposed research, not yet executed. AI-assisted draft for Mou Rakshit's review. No empirical findings or completed experiments are claimed.

## Experimental design
Compare baseline workflows against bounded retries, checkpointing and validation on deterministic mock tools.

## Metrics
Task completion, duplicate side effects, recovery rate, cost.

## Initial test cases
Transient failures, malformed responses, interrupted workflows.

## Reproducibility plan
Use synthetic data only; version fixtures, prompts, model identifiers and settings. Freeze test cases before running. Compare OpenAI and Anthropic APIs where access permits. Record raw outputs, failures, costs and repeated trials. Report uncertainty and limitations; do not infer causation beyond the controlled design.

## Next steps
- [ ] Review hypothesis and protocol
- [ ] Build fixtures and deterministic scoring tests
- [ ] Implement model adapters
- [ ] Run baseline and controlled comparisons
- [ ] Review results and publish reproducible report

No client or employer data is authorized for this project.

## Pilot implementation — 2026-12-24

AI-assisted draft pending independent review. The synthetic standard-library Python pilot in `reliability_pilot.py` has six fixed fault sequences and eight local unit tests. Run `python reliability_pilot.py -v` from this directory. The two arms share a three-attempt budget; the protected arm combines idempotency and acknowledgement validation. The local tests passed (8/8). This is a deterministic tool simulation, not evidence about LLM behavior.

The in-memory ledger approximates durable storage; no actual process restart, input-validation stage, independent checkpoint persistence, model calls, or production side effects are implemented. The case named restart represents a sequence of lost acknowledgement and transient failure, not an actual restart. Completion scoring currently checks a reported completion and exactly one stored order; it does not independently score acknowledgement validity. Before running an empirical study, separate the two controls in a factorial design, add durable checkpoints and real restart tests, expand and hold out cases, define acknowledgement validity as an additional metric, then freeze the protocol before model experiments. No costs or model outcomes have been measured.
