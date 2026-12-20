# How does data quality affect grounded AI answers?

Status: proposed research, not yet executed. AI-assisted draft for Mou Rakshit's review. No empirical findings or completed experiments are claimed.

## Experimental design
Inject controlled missingness, staleness, duplicates and conflicting values into a fixed synthetic dataset.

## Metrics
Answer accuracy, calibrated abstention, error detection.

## Initial test cases
Missing records, stale snapshots, duplicate keys.

## Reproducibility plan
Use synthetic data only; version fixtures, prompts, model identifiers and settings. Freeze test cases before running. Compare OpenAI and Anthropic APIs where access permits. Record raw outputs, failures, costs and repeated trials. Report uncertainty and limitations; do not infer causation beyond the controlled design.

## Next steps
- [ ] Review hypothesis and protocol
- [ ] Build fixtures and deterministic scoring tests
- [ ] Implement model adapters
- [ ] Run baseline and controlled comparisons
- [ ] Review results and publish reproducible report

No client or employer data is authorized for this project.
