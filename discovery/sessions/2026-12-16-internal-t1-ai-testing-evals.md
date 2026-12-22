# Internal Session: T1 AI Testing, Evals & Smoke Test Pipeline

**Date:** 2026-12-16 (from the recording file name, GMT)
**Call type:** Internal discovery session
**Team:** T1 (Enterprise Automation / AI Chat QA), with AgentScore
**Source file:** GMT20261216-153123_Recording.transcript.vtt
**Analyst:** Andrew Demers
**References:**

- [MtoA Evals: 4-Layer Evaluation Architecture (Confluence)](https://tricentis.atlassian.net/wiki/x/UAGldQE)
- [T1 Nightly Smoke Pipeline Workflow (GitHub Actions)](https://github.com/Tricentis-AI/ATA-ATC-Automation/actions/workflows/run-t1-nightly-smoke.yml)
- Live Dashboards: [T1 Test Tracker](https://urban-fiesta-mkz4zww.pages.github.io/mtoa/matrix/index.html) | [MtoA Evals](https://urban-fiesta-mkz4zww.pages.github.io/mtoa/matrix/evals/index.html)

**Participants** (the VTT uses names, not `SPEAKER_` labels):

- **Elvin Senoymak**, T1 QA / test automation (authored the MtoA Evals Confluence architecture doc). Label: `Elvin Senoymak`.
- **Andrew Demers**, AgentScore. Label: `Andrew Demers`.

---

## Summary

Elvin walked through how the T1 team tests AI Chat and agentic workflows across Tosca Cloud, qTest ATC, and Tosca Commander using scheduled sanity checks, a Playwright-based nightly smoke suite, and a 4-layer MtoA evaluation framework. Environment and MCP connection instability across multiple moving systems is the biggest time sink, compounded by non-deterministic agent outputs and near-daily test maintenance when engineering changes the underlying agents. Elvin agreed to pilot AgentScore in about two weeks and recommended speaking with Hayden Truman, who created the `ATA-ATC-Automation` repository.

## What we are currently doing to test AI

1. **Sanity test suite (lightweight health checks)**
   - Runs on GitHub runners on a schedule (stated: once every 8 hours; repo also notes an hourly read-only sanity workflow `run-mtoa-tosca.yml`).
   - Covers manual automation, change automation, and enterprise automation broadly.
   - Does not run end-to-end; checks that AI Chat, the T1 agent, and connected components are up and responding.
2. **Nightly smoke test suite (end-to-end)**
   - Work in progress (`run-t1-nightly-smoke.yml`), covering end-to-end test case authoring and asset editing via AI Chat on Tosca Cloud, ATC on qTest, and adapting the new expert agent to Tosca Commander.
3. **MtoA Evals & 4-layer evaluation architecture**
   - Plugged directly into the smoke E2E runs because standard E2E tests are "two-dimensional" (binary pass/fail on a UI action) and insufficient for agentic systems.
   - Scores runs across **50 baseline points + 120 layered points** (from the Confluence architecture doc):
     - **Baseline — Agent behavior (50 pts):** Completion (25), Chat hygiene (10), Latency SLA — 5m target / 12m ceiling (8), Ambiguity handling on Lousy inputs (7).
     - **Layer 1 — Asset quality (50 pts):** Opens the generated Tosca test via the Builder API to check artifact opened, step completeness, verification coverage, data fidelity, and asset hygiene.
     - **Layer 2 — Semantic step fidelity (30 pts):** Compares manual steps to generated steps (intent, assertions, data alignment, ordering). Deterministic by default against a 15-case golden dataset, with an optional LLM-as-a-Judge.
     - **Layer 3 — Zero-touch execution (40 pts):** Runs the generated test in an ephemeral playlist on a Tricentis Cloud Agent without manual fixes (penalizes self-healing; excludes Cloud Agent infrastructure failures from product pass rate).
     - **Layer 4 — Trajectory, OTel & drift (telemetry, unscored):** Passive chat stream listener tracking turns, tool calls, redundant calls (hashed args), tool errors, and tool efficiency; optional OTel Agent Score bridge; nightly MAD drift check (±8% band: Provisional / In-Band / Watch / Confirmed Regression).
   - **Ship verdict thresholds:** **READY** ≥ 85% overall (and ≥ 85% Good tier), **CAUTION** ≥ 65%, **BLOCKED** < 65%. Goal is to plug this into CI pipelines as a delivery gate.

## Biggest problems

1. **Environment and multi-system instability (top pain point):**
   - "The thing that we spend the most time on is environment instabilities... even if we have some automated tests, we can't really sometimes run them." — Elvin Senoymak
   - Too many moving parts working together (standalone AI Chat, AI Chat on Tosca Cloud, qTest, MCP connections, multiple backend services), making the setup leaky and consuming most of the team's time.
   - File upload flows and the Lousy tier of the qTest flow still time out in `dev`.
2. **Non-determinism of agentic systems:**
   - "In a regular end-to-end test... you know what's gonna come up next, like if you click on that specific button, but here you don't know what's gonna come up." — Elvin Senoymak
   - Agent responses vary every run, requiring dynamic keyword/outcome checks and LLM verification instead of exact assertions.
3. **Near-daily test maintenance churn:**
   - Tests are updated "almost every day" (stated) because underlying systems change frequently—for example, recently replacing the agents behind AI Chat with expert agents changed both the chat UI and behavior, breaking existing tests.
4. **Incomplete cost and drift telemetry:**
   - Token usage and estimated USD cost fields exist in the eval schema, but the chat stream does not expose usage yet (pending OTel trace wiring with Better Stack and AgentScore credentials in CI).
   - Drift detection remains `Provisional` until enough stable nightly history is collected.

## Process for creating and maintaining scenarios

1. **Matrix catalog (**`EA-Automation/catalog/t1-test-matrix.json`**):** 40 tracked Cloud/SaaS flows across Manual-to-Automation (M2A), Requirement-to-Automation (R2A), and Defect-to-Automation (D2A), parameterized by **App** (`web`, `fiori`, `sapgui`, `salesforce`) × **Difficulty / Quality tier** (`easy`/Good, `medium`/Medium, `hard`/Lousy).
2. **Playwright E2E + eval specs:** Scenarios are authored as Playwright specs that create/approve fixtures (e.g., qTest manual test cases), drive AI Chat with generated prompts, and attach passive listeners for backend responses, console logs, and chat trajectory.
3. **Dynamic verification:** Uses LLM verification (and/or deterministic semantic alignment) to verify completion and inspect generated Tosca assets rather than brittle text matching.
4. **Change-driven updates:** Triggered whenever engineering updates the underlying agent architecture, prompts, or chat UI.

## How the nightly smoke tests work (`run-t1-nightly-smoke.yml`)

- **Schedule & triggers:** Runs nightly at **02:00 UTC** against `staging` (never customer `prod-eu/us/apac`), or manually via `workflow_dispatch` (`staging`, `prod-test`, or `dev`).
- **Job 1 —** `resolve-targets`**:** Resolves configured environments and expands selected flows (default `all-phase1`: `M2A-02`, `M2A-08`, `R2A-01.2`) into parallel matrix jobs.
- **Job 2 —** `run-t1-smoke` **(**`tricentis-enterprise-staticip-runner`**, 150 min timeout/flow):**
  - Uses static-IP enterprise runners because the Tosca/qTest WAF blocks standard GitHub-hosted runners.
  - Runs flows in parallel (~3x faster) across `apps` × `difficulties`, with optional `--repeat-each` (`1` or `3` for flake measurement), `exec_verify` tiers, and optional `llm_judge`.
  - A typical spec (`m2a-02-qtest-via-tosca-chat.spec.js`) skips gracefully if env credentials/assets aren't configured, starts `watchChatTrajectory(page)`, creates/approves a qTest manual test case via REST API, opens Tosca Cloud AI Chat, sends the prompt (`buildAutomateQtestCasePrompt`), drives chat cards, inspects the generated Tosca asset via Builder API (Layer 1), optionally runs it on a Cloud Agent in an ephemeral playlist (Layer 3), and writes a structured eval capture.
- **Job 3 —** `aggregate-t1-smoke`**:** Runs `scripts/evaluate-mtoa-evals.js` and `scripts/summarize-t1-matrix.js` to compute per-flow RAG status (**Green**: all tiers pass; **Yellow**: Easy passes, Medium/Hard fails; **Red**: Easy fails), posts Slack alerts to `#t1-testing-results` on Yellow/Red runs, and enforces the RAG gate.
- **Job 4 —** `publish-t1-matrix-dashboard`**:** Builds and pushes updated static dashboards to the `results` branch (`mtoa/matrix/`), updating the GitHub Pages **T1 Test Tracker** and **MtoA Evals** dashboards.

## Decisions

- **AgentScore pilot:** Elvin agreed to test AgentScore on her T1 workflows once a testable build is ready (~2 weeks) and share feedback on whether it simplifies running and comparing tests.

## Action items

| # | Action | Owner | Due | Status |
|---|--------|-------|-----|--------|
| 1 | Reach out to **Hayden Truman** (creator of `ATA-ATC-Automation`) to learn about his agentic testing setup and pain points | Andrew Demers | Not set | Open |
| 2 | Share an AgentScore build with Elvin for an internal pilot | Andrew Demers | ~2 weeks | Open |
| 3 | Review MtoA Evals and `ATA-ATC-Automation` for AgentScore integration opportunities (e.g., OTel token/cost bridge) | Andrew Demers | Not set | Open |
## What this means for AgentScore
We need to offer value and *complement* the existing capability that GitHub Actions + Playwright + MtoA evals offers, not compete with it:
  - Proven judge trust instead of uncalibrated scoring
    - T1's `evaluate-mtoa-evals.js` computes a 170-point rubric and an optional `--llm-judge`, but it has no calibration loop—no held-out human labels, no Cohen's κ, no fail recall (missed bugs), no false-alarm rate, and no judge repeatability check (Fleiss' κ).
    - AgentScore proves whether the automated grader actually agrees with QA before anyone trusts a `READY` / `BLOCKED` gate.
  - Plain language human triage that feeds back into the grader
    - When T1's nightly run goes Yellow/Red, a tester still has to dig through Playwright artifacts, JUnit XML, and JSON captures to understand what broke.
    - AgentScore surfaces only failed and judge-unsure runs in a plain-language step-by-step trace viewer (collapsing passing steps, highlighting tool errors, side-by-side expected vs. actual), lets QA label *Correct / Incorrect (+ why) / System problem* in seconds, and uses those labels to improve the judge.
  - Break the "near-daily" test maintenance cycle
    - Elvin noted they update tests *"almost every day"* because engineering swaps agents or changes the chat UI, breaking Playwright selectors and custom chat listeners (`watchChatTrajectory`).
    - AgentScore evaluates from OTel traces or exports organized by Tasks, decoupling quality checks from brittle UI/DOM assertions.
  - Automatic task discovery and test-suite growth (not a hand-coded matrix)
    - T1's 40-flow matrix (`t1-test-matrix.json`) is manually authored and only 3 flows are implemented in Phase 1.
    - AgentScore automatically clusters real traces into Tasks, builds test suites from real failures, imports external benchmarks, and generates draft task variants for human approval.
  - Native OTel telemetry for tokens, cost, and tool use + coding-agent fix loop
    - T1's Layer 4 explicitly has a gap today: token usage and USD cost are empty because the chat UI stream doesn't expose them - they are waiting to wire OTel + AgentScore in CI.
    - AgentScore captures full OTel spans (tokens, cost, latency, tool arguments, errors) and exposes them via AgentScore MCP so a developer's coding agent can pull failing traces, fix the agent, and re-run.
  - Reusable QA product across all agents - not just a bespoke repo for each agent
    - T1 had to build and maintain custom Node scripts (`evaluate-mtoa-evals.js`, `summarize-t1-matrix.js`, `build-t1-matrix-dashboard.js`), a GitHub Pages `results` branch, and Slack webhooks just for Tosca Cloud MtoA.
    - AgentScore gives any team (ATA, T1, Salvation Army on Snowflake Cortex, Copilot Studio, etc.) multi-agent, multi-test-set evaluation and shareable buyer reports out of the box—with zero custom dashboard plumbing.
### Where they complement each other 
AgentScore doesn't need to replace T1's static-IP Playwright runner for logging into Tosca Cloud, creating qTest fixtures, or executing generated tests on a Tricentis Cloud Agent (Layer 3). The best division of labor is:
- T1's GitHub runner drives the environment, fixtures, and Cloud Agent execution → emits OTel traces + Layer-1/Layer-3 outcomes.
- AgentScore owns task grouping, plain-language triage, calibrated LLM judging, token/cost/latency comparison, and defensible release reports.

## Parking lot

- Wiring Better Stack / AgentScore OTel credentials in CI to populate token and USD cost metrics in Layer 4 of MtoA Evals.

## Transcript notes

- **Corrections applied:**
  - "Tiwan" → T1.
  - "Q-Test" → qTest.
  - "eugos" → evals.
  - "leaky" → flaky (context: "so many moving parts is making it, leaky").
- **Unconfirmed names and roles:**
  - Hayden Truman: mentioned by Elvin as the creator of the `ATA-ATC-Automation` repository; exact title not stated.
