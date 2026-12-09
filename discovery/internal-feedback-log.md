# Internal Feedback Log

One summary per internal session, newest on top. Full debriefs stay in `sessions/`. The recurring-asks rollup is at the bottom.

## 2026-12-03: ATA AI chat test validation (Eran Sher, Udi Weinberg, Catalin Vasilescu, liornabat)

- ATA runs about 200 hand-written prompts through the AI chat nightly, driven by Playwright on six AWS VMs. About 10% of cases fail for flaky reasons.
- Catalin spends 3-4 hours each morning checking results by hand. "Task completed" does not show that the test is correct.
- Agreed: validation time comes first. Leo confirms that test-run traces reach AgentScore, then works side by side with Catalin.
- Open: who owns the ATA agent in engineering, and the approvals Colwell needs for trace export.
- Debrief: [ATA AI chat test validation](sessions/2026-12-03-internal-ata-ai-test-validation.md)

## Recurring asks (internal)

Internal sessions only. External asks roll up in [customer-feedback-log.md](customer-feedback-log.md).

- **Know whether the agent's output is correct without a person checking every run.** Sessions: [Internal eval benchmarks](sessions/2026-11-04-internal-eval-benchmarks.md) and [ATA AI chat test validation](sessions/2026-12-03-internal-ata-ai-test-validation.md).
- **Run a batch of prompts or scenarios on demand and grade the result.** One session so far: [ATA AI chat test validation](sessions/2026-12-03-internal-ata-ai-test-validation.md). It joins the rollup once a second internal session raises it.
