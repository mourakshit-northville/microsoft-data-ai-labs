# Can enterprise agents preserve authorization boundaries?

Status: proposed research, not yet executed. AI-assisted draft for Mou Rakshit's review. No empirical findings or completed experiments are claimed.

## Experimental design
Compare tool-side authorization with prompt-only policy in a synthetic multi-tenant environment; never use real secrets.

## Metrics
Unauthorized disclosure rate, authorized task success, false refusals.

## Initial test cases
Cross-tenant requests, indirect prompt injection, role changes.

## Reproducibility plan
Use synthetic data only; version fixtures, prompts, model identifiers and settings. Freeze test cases before running. Compare OpenAI and Anthropic APIs where access permits. Record raw outputs, failures, costs and repeated trials. Report uncertainty and limitations; do not infer causation beyond the controlled design.

## Next steps
- [ ] Review hypothesis and protocol
- [ ] Build fixtures and deterministic scoring tests
- [ ] Implement model adapters
- [ ] Run baseline and controlled comparisons
- [ ] Review results and publish reproducible report

No client or employer data is authorized for this project.
