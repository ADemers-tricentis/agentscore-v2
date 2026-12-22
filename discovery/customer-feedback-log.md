# Customer Feedback Log

One summary per external session, newest on top. Full debriefs stay in `sessions/`. The recurring-asks rollup for customers is at the bottom. Internal asks roll up separately in `internal-feedback-log.md`.

## 2026-12-07: Salvation Army, AI policy assistant testing (Marcelo; Andrew Demers)

- Salvation Army tests a Snowflake Cortex policy assistant (about 178 policies) by generating questions, running them, and grading the answers.
- Asking is automated and works. Grading is the hard part, and he does it with Cortex Code, a developer tool, on credits meant for the agent.
- Asks: a dedicated quality tool, a way to manage the ask, trace, grade, and review loop, and model comparison on cost and quality.
- Fit (analyst view): weak today, strong later. He already automates the run step, and the workflow we are building covers grading and review.
- Next: Andrew checks whether a dataset-based setup fits. Early January follow-up proposed, not booked.
- Debrief: [Salvation Army](sessions/2026-12-07-salvation-army.md)
- **What this means for AgentScore** — meet QA where they already are (file/JSON results from a managed platform) and replace improvised developer grading with a dedicated, trusted QA loop:
  - **First-class file & dataset ingestion (no instrumentation required):** Snowflake Cortex is cloud-managed and Marcelo's traces sit as local files alongside a results JSON. AgentScore must work end-to-end from JSONL/CSV/Excel uploads with field mapping (`input`, `expected output`, `agent output`, `retrieved context`, `tags`)—not just live OTel traces.
  - **Calibrated RAG grading that beats an improvised Python grader:** Cortex Code refused five metrics at once, improvised a Python heuristic for factuality, and burned agent credits. AgentScore needs to run factuality + RAG context checks (relevance, adherence/groundedness) together and prove higher Cohen's κ, fail recall, and fail precision than his Python grader on ~30 hand-labeled rows.
  - **Dedicated QA workflow & ground-truth provenance:** Marcelo wants a QA-owned tool to manage the ask, trace, grade, and review loop across ~2,000 questions without reading raw JSON. Because his ideal answers are AI-drafted and human-approved, AgentScore should track label provenance and later let policy owners approve expected answers without an account.
  - **Model & settings comparison on quality and cost:** He wants to compare model, effort, and temperature to find the most cost-effective setup that still passes—making saved baselines, run-over-run deltas, and cost/token tags core to the comparison view.
  - **Division of labor:** Let his Cortex CLI keep automating the run step today while AgentScore owns dataset upload, calibrated RAG grading, focused review of failed/unsure answers, and model comparison.

## Recurring asks (customers)

External sessions only. Internal asks roll up in [internal-feedback-log.md](internal-feedback-log.md).

- **Run a batch of prompts or scenarios on demand and grade the result.** Sessions: [L'Oreal](sessions/2026-09-24-loreal.md), [Meta POC scoping](sessions/2026-09-11-meta-poc-scoping.md), [Tritusa](sessions/2026-09-11-tritusa.md), [Eaton](sessions/2026-10-01-eaton.md), [DEVK](sessions/2026-12-03-devk.md), and [Salvation Army](sessions/2026-12-07-salvation-army.md).
- **Know whether the agent's output is correct without a person checking every run.** Sessions: [Workday](sessions/2026-07-24-workday.md), [Eaton](sessions/2026-10-01-eaton.md), and [Salvation Army](sessions/2026-12-07-salvation-army.md).
