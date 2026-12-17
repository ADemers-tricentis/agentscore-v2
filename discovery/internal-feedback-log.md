# Internal Feedback Log

One summary per internal session, newest on top. Full debriefs stay in `sessions/`. The recurring-asks rollup is at the bottom.

## 2026-12-16: T1 AI testing, evals & smoke test pipeline (Elvin Senoymak, Andrew Demers)

- T1 runs scheduled sanity checks (every 8 hours), a Playwright nightly smoke suite (`run-t1-nightly-smoke.yml`) on static-IP GitHub runners across Flow × App × Difficulty tiers, and a 4-layer MtoA Evals framework (Baseline + Asset quality + Semantic fidelity + Zero-touch Cloud Agent execution + Trajectory/OTel drift) with READY (≥85%), CAUTION (≥65%), and BLOCKED (<65%) verdicts.
- Top pain point is environment and MCP connection instability across multiple moving systems (standalone AI Chat, Tosca Cloud AI Chat, qTest), followed by non-deterministic agent outputs and near-daily test updates when engineering changes underlying agents (e.g., switching to expert agents).
- Agreed: Elvin will pilot AgentScore in ~2 weeks; Andrew will reach out to Hayden Truman (creator of `ATA-ATC-Automation`).
- Open: wiring Better Stack / AgentScore OTel credentials in CI to populate token and USD cost metrics in Layer 4.
- Debrief: [T1 AI testing, evals & smoke test pipeline](sessions/2026-12-16-internal-t1-ai-testing-evals.md)
- **What this means for AgentScore** — complement GitHub Actions + Playwright + MtoA Evals rather than compete with it:
  - **Proven judge trust instead of uncalibrated scoring:** T1's `evaluate-mtoa-evals.js` computes a 170-point score and an optional `--llm-judge`, but has no calibration loop—no held-out human labels, Cohen's κ, fail recall, false-alarm rate, or judge repeatability (Fleiss' κ). AgentScore proves whether the automated grader agrees with QA before anyone trusts a `READY` / `BLOCKED` gate.
  - **Plain-language human triage that feeds back into the grader:** When T1's nightly run goes Yellow/Red, a tester still digs through Playwright artifacts, JUnit XML, and JSON captures. AgentScore surfaces only failed and judge-unsure runs in a plain-language step-by-step trace viewer (collapsing passing steps, highlighting tool errors, side-by-side expected vs. actual), lets QA label *Correct / Incorrect (+ why) / System problem* in seconds, and uses those labels to improve the judge.
  - **Break the near-daily test maintenance cycle:** Elvin updates tests *"almost every day"* when engineering swaps agents or changes chat UI, breaking Playwright selectors and `watchChatTrajectory`. AgentScore evaluates from OTel traces or exports organized by Tasks, decoupling quality checks from brittle UI/DOM assertions.
  - **Automatic task discovery and test-suite growth (not a hand-coded matrix):** T1's 40-flow matrix (`t1-test-matrix.json`) is manually authored with only 3 flows implemented in Phase 1. AgentScore automatically clusters real traces into Tasks, builds test suites from real failures, imports external benchmarks, and generates draft task variants for human approval.
  - **Native OTel telemetry (tokens, USD cost, tool spans) + coding-agent fix loop:** T1's Layer 4 token and cost fields are currently empty because the chat stream doesn't expose them. AgentScore captures full OTel spans and exposes failures via AgentScore MCP so a developer's coding agent can pull failing traces, fix the agent, and re-run.
  - **Division of labor:** Let T1's static-IP Playwright runner drive the environment, qTest fixtures, and Cloud Agent execution (Layer 3), while AgentScore owns task grouping, plain-language triage, calibrated LLM judging, token/cost/latency comparison, and defensible release reports across all agents.

## 2026-12-03: ATA AI chat test validation (Eran Sher, Udi Weinberg, Catalin Vasilescu, liornabat)

- ATA runs about 200 hand-written prompts through the AI chat nightly, driven by Playwright on six AWS VMs. About 10% of cases fail for flaky reasons.
- Catalin spends 3-4 hours each morning checking results by hand. "Task completed" does not show that the test is correct.
- Agreed: validation time comes first. Leo confirms that test-run traces reach AgentScore, then works side by side with Catalin.
- Open: who owns the ATA agent in engineering, and the approvals Colwell needs for trace export.
- Debrief: [ATA AI chat test validation](sessions/2026-12-03-internal-ata-ai-test-validation.md)

## Recurring asks (internal)

Internal sessions only. External asks roll up in [customer-feedback-log.md](customer-feedback-log.md).

- **Know whether the agent's output is correct without a person checking every run.** Sessions: [Internal eval benchmarks](sessions/2026-11-04-internal-eval-benchmarks.md), [ATA AI chat test validation](sessions/2026-12-03-internal-ata-ai-test-validation.md), and [T1 AI testing, evals & smoke test pipeline](sessions/2026-12-16-internal-t1-ai-testing-evals.md).
- **Run a batch of prompts or scenarios on demand and grade the result.** Sessions: [ATA AI chat test validation](sessions/2026-12-03-internal-ata-ai-test-validation.md) and [T1 AI testing, evals & smoke test pipeline](sessions/2026-12-16-internal-t1-ai-testing-evals.md).
- **Measure response time and token/USD cost per run.** Sessions: [ATA AI chat test validation](sessions/2026-12-03-internal-ata-ai-test-validation.md) and [T1 AI testing, evals & smoke test pipeline](sessions/2026-12-16-internal-t1-ai-testing-evals.md).
