# ATA Eval Experiment

## The problem as we understand it

Catalin, the ATA test engineer, is spending 3 - 4 hours per day checking the results from ATA. These are ~200 hand-written prompts that is run through AI Chat using Playwright. Major problems:

- Completed != correct: The test runner only tells if the task has been completed ("succeeded"), not if the test is actually correct.
- ~10% flakiness: Roughly 10% of nightly cases fail for flaky reasons, and infra/env failures aren't clearly separated from genuine agent errors
- Model changes break the suite: Switching models causes regressions (Haiku 4.5 once turned the entire suite red; they moved from Haiku to Sonnet 5.5 before release).
- No coverage, latency, or cost checks: Nobody reviews the 200 prompts for missing critical scenarios, and response time and token cost aren't measured.

## Questions to answer:

1. Can we meaningfully reduce the time it takes to evaluate the results from ATA testing?
2. Can we still guarantee accuracy?
3. **Data sufficiency:** Do the OpenTelemetry traces alone have enough signal to judge whether a generated test is correct, or do we also need Tosca ScratchBook logs (or Playwright output)?
4. **Flaky vs. real failures:** Can we reliably separate the ~10% flaky/infrastructure failures (timeouts, Playwright/driver errors) from genuine agent errors - and should that be a deterministic pre-check?
5. **Trust in practice:** What evidence actually makes Catalin comfortable *not* checking the remaining ~180 passing runs by hand (plain-language κ, fail recall/precision, side-by-side disagreements)?
6. **Judge repeatability:** Is the LLM judge consistent enough across repeated runs on the same ATA outputs (Fleiss' κ ≥ 0.80) to be trusted?
7. **Regression detection:** When the underlying agent model or prompt changes (like the Haiku → Sonnet switch), does the calibrated rubric catch real regressions without needing to be rebuilt from scratch?
8. **Generalizability:** How much of what works for ATA carries over to external customers testing conversational/workflow agents vs. being bespoke to ATA and Tosca?

## What metrics should we capture

### Primary (from the questions above)

- **Morning validation time:** Drop from 3–4 hours to minutes (**target: < 30 min** per nightly run of ~200 prompts).
- **Fail recall ("failures it catches"):** **Target: ≥ 95%** (false-pass rate ≤ 5%). False passes are the main failure mode today - everything says "completed" even when the test is wrong.
- **Fail precision ("flags that were right"):** **Target: ≥ 80%**. Keeps Catalin's review queue from filling with false alarms.
- **Judge–human agreement (Cohen's κ on holdout):** **Target: ≥ 0.80** (*Trusted*), 0.60–0.80 (*Caution*), < 0.60 (*Not trusted*). Measured on a held-out ~30% of labeled cases so we aren't just fitting the rubric to the training labels.
- **Judge repeatability (Fleiss' κ):** **Target: ≥ 0.80** across repeated judge runs on the same output.

### Secondary (diagnostic)

- **Flaky vs. real failure separation:** Share of the ~10% flaky/infra failures (timeouts, Playwright/driver errors) cleanly separated from genuine agent errors.
- **Time to a calibrated rubric:** End-to-end time from first data ingest to a *Trusted* or *Caution* verdict (**target: < 2 hours**).
- **Labeling burden:** Actual time Catalin spends labeling the ground-truth set (minimum 30 cases, with at least ~10 real failures if available so recall is meaningful).

*(Note: The κ, recall, and precision thresholds above are working assumptions from* `product/agentscore-prd.md` *and should be refined using this pilot's data.)*

## Scope & non-goals

- **In scope:** Morning validation of the ~200 nightly runs, confirming trace completeness, defining "correct" per test with Catalin, and calibrating a rubric on labeled ground truth.
- **Out of scope (parked for later):** Prompt coverage review, generating more prompts, response time / token cost criteria, and replacing Playwright with Tosca.

## Experiment plan

1.

## Success / stop criteria

- **Pass:** Morning review drops to **< 30 min** AND the rubric achieves *Trusted* on holdout (κ ≥ 0.80, fail recall ≥ 95%, fail precision ≥ 80%, repeatability ≥ 0.80) with Catalin willing to rely on it.
- **Partial / iterate:** Review time drops meaningfully, but rubric lands in *Caution* (κ 0.60–0.80) or flaky failures still pollute the queue—identify whether the gap is missing data (e.g. ScratchBook logs) or rubric design.
- **Stop / pivot:** Traces lack the signal needed to judge correctness, labeling 30+ cases is too heavy for the tester, or judge repeatability/recall stays below threshold even after rubric tuning.

## Open questions & blockers

- **Trace stream:** Are nightly Playwright test-run traces a separate stream from the ATA traces already in AgentScore?
- **Data sufficiency:** Do traces alone show whether the generated test is correct, or do we need to ingest Tosca ScratchBook logs alongside them?
- **Agent ownership:** Who owns the ATA agent in engineering if we need agent-side or instrumentation changes?
- **Second tester:** Should we bring the second ATA tester into the pilot to avoid single-tester bias?
