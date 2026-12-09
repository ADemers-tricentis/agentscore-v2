# Customer Feedback Log

One summary per external session, newest on top. Full debriefs stay in `sessions/`. The recurring-asks rollup for customers is at the bottom. Internal asks roll up separately in `internal-feedback-log.md`.

## 2026-12-07: Salvation Army, AI policy assistant testing (Marcelo; Andrew Demers)

- Salvation Army tests a Snowflake Cortex policy assistant (about 178 policies) by generating questions, running them, and grading the answers.
- Asking is automated and works. Grading is the hard part, and he does it with Cortex Code, a developer tool, on credits meant for the agent.
- Asks: a dedicated quality tool, a way to manage the ask, trace, grade, and review loop, and model comparison on cost and quality.
- Fit (analyst view): weak today, strong later. He already automates the run step, and the workflow we are building covers grading and review.
- Next: Andrew checks whether a dataset-based setup fits. Early January follow-up proposed, not booked.
- Debrief: [Salvation Army](sessions/2026-12-07-salvation-army.md)

## Recurring asks (customers)

External sessions only. Internal asks roll up in [internal-feedback-log.md](internal-feedback-log.md).

- **Run a batch of prompts or scenarios on demand and grade the result.** Sessions: [L'Oreal](sessions/2026-09-24-loreal.md), [Meta POC scoping](sessions/2026-09-11-meta-poc-scoping.md), [Tritusa](sessions/2026-09-11-tritusa.md), [Eaton](sessions/2026-10-01-eaton.md), [DEVK](sessions/2026-12-03-devk.md), and [Salvation Army](sessions/2026-12-07-salvation-army.md).
- **Know whether the agent's output is correct without a person checking every run.** Sessions: [Workday](sessions/2026-07-24-workday.md), [Eaton](sessions/2026-10-01-eaton.md), and [Salvation Army](sessions/2026-12-07-salvation-army.md).
