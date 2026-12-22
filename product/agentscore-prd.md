# AgentScore v2 PRD

**Status:** Draft for review (replaces `product/v2-prd.md`)  
**Sources:** `strategy/how-to-win.md`, `strategy/2026-12-04-what-we-learned-first-attempt.md`, `research/experiments/2026-12-10-ata-experiment.md`, and `discovery/` session debriefs and feedback logs.

---

## 1. Summary & Core Principles

AgentScore v2 is an end-to-end AI agent testing and evaluation platform. It lets QA testers and agent teams ingest traces or test files, automatically organize agent behavior into **tasks** and **test suites**, label only the runs that need human judgment, prove they can trust the automated LLM judge, and run automated test suites at scale—without needing to be an AI expert or knowing how to author a rubric.

It walks the user through five connected stages:

1. **Ingestion setup** — Connect live traces (OpenTelemetry, or import from Better Stack, Datadog, etc.) or upload files (JSONL, CSV, Excel, Markdown) with guided field mapping and an upfront ingestion check.
2. **Task recognition & test suite creation** — Automatically sort traces and exports into named **Tasks**, generate a versioned **Test Suite** with auto-configured **Checks**, and optionally pull in external test sets or generate draft task variants.
3. **Focused review & plain-language labeling** — Surface only failed and judge-unsure runs in a plain-language step-by-step trace viewer (auto-collapsing irrelevant steps, highlighting tool calls and errors) where users mark *Correct*, *Incorrect (+ why)*, or *System problem* separately.
4. **Judge calibration** — Calibrate the LLM-as-a-judge against human labels on a held-out split and display **Cohen's κ** directly alongside **Failures caught**, **Verdicts matched**, and **False alarms**, with side-by-side disagreement triage and one-click check tweaks.
5. **AI test automation run, results & comparison** — Run test suites automatically (via direct endpoint, external runner/CI, or an **AgentScore MCP** that instructs the user's agent), view exact pass/fail counts by Task, Check, and multi-run consistency, compare against saved baselines over time, and share a read-only buyer report with trust evidence attached.

### Non-negotiable product principles

- **Never blur results and trust.** The product produces two distinct outputs and never hides them behind a single rolled-up overall percentage score:

| Output | Question it answers | Plain-language form |
|---|---|---|
| **Pass / fail results** | What actually passed, failed, flipped, or hit a system error? | "146 passed all 3 runs, 37 failed all 3 runs, 31 flipped, 12 system errors. By task: Create test case 42/45 passed; Policy lookup 31/40 passed." |
| **Judge trust** | Can I believe these automated grades? | "κ = 0.84 (Trusted) · Matched you on 27 of 30 cases · Caught 11 of 12 failures · 1 false alarm." |

- **No rubric jargon.** Users see "What we'll check" in plain language, not rubric engineering terminology.
- **Separate system problems from agent errors.** Timeouts, Playwright/driver crashes, and 5xx errors must never pollute agent accuracy metrics.
- **Accessible to QA, honest to engineers.** Plain language leads every screen; statistical rigor (confidence intervals, holdout splits, confusion matrix, Fleiss' κ) is visible or one click away.

---

## 2. Problems We Are Solving

Teams testing AI agents hit the same bottlenecks in different forms. Each problem below is grounded in a specific session, and each maps to a capability in this PRD.

| # | Problem | Evidence | What AgentScore does about it |
|---|---|---|---|
| 1 | **Grading is missing or untrusted.** Some teams have no check beyond "the task completed." Others grade with a developer tool or an LLM judge they have not verified. Either way they fall back to checking outputs by hand. | Eran (ATA, `2026-12-03`) put this first in the pilot: Catalin spends 3–4 hours every morning, and any automated validation has to match the quality of that manual inspection in less time. Catalin cannot tell whether the steps are what he wanted, and a Cursor check "could see only succeeded, but succeeded doesn't mean anything." Eran: "the task was completed even doesn't mean anything." Marcelo (Salvation Army, `2026-12-07`): grading is "the biggest struggle." Cortex Code improvised a Python grader, refused five metrics at once, and a wrong answer still scored 70 on relevance. Internal eval session (`2026-11-04`): an ATA score of 93 "feels too high" and the judge is not repeatable. Buyers ask the same question: Workday ("why trust the judge"), Eaton (ground truth), Tritusa (where 63.4 came from), DEVK (sample size). | Calibrated LLM judging on a held-out labeled set, reporting Cohen's κ, fail recall, fail precision, and judge repeatability (Fleiss' κ) with a plain-language trust verdict (`CAL`). |
| 2 | **No dedicated QA workflow to manage the loop.** Asking, tracing, grading, and reviewing happen across scripts, JSON files, and developer tools, and QA has nothing of its own. | Marcelo: "i don't have a good way of managing that workflow," and he wants "something more dedicated to quality as opposed to have to use the tools that the developers have," on credits meant for the agent. ATA already runs the prompts (Playwright, ~200 cases, six AWS VMs) and then loses the morning to inspection in Tosca and Cursor. | One product covering ingestion, task grouping, focused review, calibration, runs, and a shareable report (`ING` through `RPT`). |
| 3 | **Reviewing results means reading raw output.** Failures are buried in JSON, JUnit, chat logs, and another agent's answers, so finding what actually broke takes hours. | Catalin confirms a test case landed in a folder through Commander MCP, then asks another agent what the test did, because he cannot see whether the steps are right. Marcelo reads pass/fail from an output JSON with no review tool. Elvin (T1, `2026-12-16`): a Yellow/Red nightly run means digging through Playwright artifacts, JUnit XML, and JSON captures. | A review queue of only failed and judge-unsure runs, with a plain-language step-by-step trace, side-by-side expected vs. actual, and labels that feed back into the judge (`LBL`). |
| 4 | **Environment and infrastructure failures drown out real agent bugs.** | Elvin: environment and MCP instability across Tosca Cloud, qTest, and AI Chat is the top time sink. "Even if we have some automated tests, we can't really sometimes run them." T1's own Layer 3 already excludes Cloud Agent infrastructure failures from the product pass rate. The ATA experiment (`2026-12-10`) still asks whether timeouts and Playwright or driver errors are mixed into ATA's nightly failures and should be split out before anyone reads the pass rate. | System problems (timeouts, driver crashes, 5xx) are labeled and reported separately from agent accuracy (`LBL-2`, `RUN-2`). |
| 5 | **Tests break whenever the agent or the model changes.** Non-deterministic output, model switches, and UI changes force reruns and test rewrites. | Catalin: about 10% of nightly cases fail because the agent is not deterministic, even on a move from A to B, and "every time when we switch to a new model, everything will be a mess." A Haiku to Haiku 4.5 switch turned the suite red. They moved from Haiku to Sonnet 5.5 before release, mainly for cost (Udi). Marcelo: "testing non-deterministic responses it's challenging," and model, effort, and temperature all change the result. Elvin: tests are updated "almost every day" because swapping in expert agents changed both the chat UI and behavior, breaking Playwright selectors. | Checks are derived from traces and tasks rather than UI selectors, versioned with the judge model, and compared run over run so a model or prompt change shows exactly what regressed (`TST`, `RPT-2`). Passed-all, failed-all, and flipped runs stay separate from system problems (`RUN-2`). |
| 6 | **Managed and third-party agents can't be instrumented.** | Marcelo: the policy assistant is hosted in Snowflake and traces live as local files on his laptop. Aptiv (Google-managed Gemini/Dialogflow), Wolters Kluwer (internal platform), and LGT Financial (in-bank MCPs) have no instrumentation surface. | File upload (JSONL, CSV, Excel, Markdown) with field mapping, plus external-runner ingestion, so grading works without live traces (`ING-2`, `ING-5`, `RUN-1`). |
| 7 | **Cost, latency, and model tradeoffs are invisible.** Teams want the cheapest setup that still passes, and nothing records what a run cost or how long a user would wait. | Eran named this the third ATA problem: "There is no other test, not response time, and not tokens." The nightly run hides slowness, and "our AI budget is exploding anyway, so the testing will be very, very expensive," which is why validation cannot go into CI. Catalin does not test either today. Marcelo wants to compare model, effort, and temperature on cost and quality. Elvin: token and USD cost fields exist in the eval schema and are empty because the chat stream does not expose them. | Token, cost, and latency captured from OTel spans and file tags, shown per run and in baseline comparisons (`RPT-2`). |
| 8 | **The test set is hand-written, and nobody checks it for gaps.** | Eran called this his first problem, then parked it until morning validation is faster. About 200 prompts across 11 scenarios, with no review for a missing critical prompt: "No one is reviewing, it's like you're working on your own." Test cases live in repo files and scenarios in Jira epics, with no test management tool. The team turned down generating about 2,000 prompts until the review works. | Task-level coverage (thin tasks, failure concentration, flakiness) and draft task variants that stay drafts until a person approves them (`TSK-3`, `TST-4`). |
| 9 | **Ground truth is expensive to produce and sits with the wrong people.** | Marcelo approves up to 25 AI-drafted questions per policy by hand (about 2,000 total) and says question approval "should come even from the people who manage this policy." The ideal answers are AI-drafted, so agreement with them partly measures agreement with another AI. | Import existing labels with provenance (human vs. AI-drafted, human-approved), focus labeling on failed and unsure cases, and (later) let domain experts approve expected answers without an account (`LBL-1`, `LBL-4`, `LBL-5`). |
| 10 | **The person who needs the result isn't the person running the test.** | The buyer on the call is rarely the engineer who connects the agent (Aptiv, Wolters Kluwer, Merito, Meta, Workday). Tritusa's client-facing HTML report failed live; BearingPoint, L'Oreal, and Eaton asked for something to show a manager. | A read-only shareable report carrying both the pass/fail breakdown and the judge trust evidence (`RPT-3`), with setup handoff via AgentScore MCP (`ING-1`, `RUN-1`). |

Two problems from the ATA call belong with ATA product and engineering. Deterministic operations such as creating a folder or moving a test case go through an LLM, and there is no single owner for the agent. Udi: "there's not a single contact point for AI."

---

## 3. Users & Jobs-to-be-Done

| Persona | Who they are | Primary job |
|---|---|---|
| **Validator / QA Tester** *(primary)* | Non-AI-expert tester responsible for verifying agent quality (e.g., Catalin on ATA, Marcelo at Salvation Army). | "Turn our traces or prompts into a repeatable test suite, tell me only the few runs I need to inspect, prove I can trust the grader, and cut my review from hours to minutes." |
| **Buyer / Manager** *(secondary)* | QA lead, delivery director, or engineering manager who defends release readiness. | "Give me a clear, shareable report showing which tasks pass or fail, whether a model change regressed us, and why I can trust the numbers." |
| **Builder / Agent Owner** *(tertiary)* | Engineer owning the agent's prompts, tools, or orchestration. | "Give me an easy setup handoff (MCP/OTel), pinpoint which step or tool call broke, and let my coding agent re-run the suite after a fix." |

Every core workflow must work for the Validator alone, every setup step must be easy to hand off to a Builder, and every result must be shareable with a Buyer.

---

## 4. Goals & Non-Goals

### Goals

1. **End-to-end QA loop in one tool:** Move smoothly from trace/file ingestion → task recognition → test suite → labeling → judge calibration → automated runs & baseline comparison.
2. **Fast time to trust:** A first-time, non-expert user reaches a *Trusted* or *Caution* judge verdict in one sitting (`[ASSUMPTION: < 2 hours including labeling]`).
3. **Radical reduction in manual triage:** Cut routine review to only failed, judge-unsure, and system-error cases—dropping ATA morning review from 3–4 hours to under 30 minutes.
4. **Honest, chance-corrected trust:** Measure judge-human agreement with Cohen's κ on a held-out split, judge repeatability with Fleiss' κ, and error direction via fail recall and fail precision.
5. **Works with the data teams actually have:** Traces (OTel or observability imports) are the richest path, but CSV/JSONL/Excel/Markdown uploads work end-to-end without instrumentation.

### Non-Goals (out of scope for v2)

- Full Tosca-native test authoring or replacing Tosca Commander as a general UI test tool.
- Fleet-level governance dashboards across dozens of agents simultaneously.
- Redesigning v1's root-cause code-fix advisor (v1 root-cause advice remains intact; v2 feeds it better trace/failure signal and MCP integration).
- Industry-specific regulatory/compliance certification packs (treat any starter pack as a small P2 experiment).

---

## 5. Core Domain Model

| Concept | Definition |
|---|---|
| **Case / Trace** | One unit of agent work: either a single-turn exchange (`input`, `agent output`, optional `expected output`, optional `retrieved context`) or a multi-turn agentic session (goal, turns, tool calls with arguments/outputs/errors, final outcome), plus optional `run ID`, `metadata`, and `tags` (model, temperature, prompt version, run date). |
| **Task** | First-class semantic grouping of what the agent was asked to do (e.g., *"Create test case"*, *"IT security policy lookup"*, *"Move folder"*). Auto-classified from ingested traces/files, editable by the user, and used as the primary organizing axis across suites, review queues, and results. |
| **Test Suite** | A versioned, named collection of Tasks and Cases—built from classified traces, uploaded files, imported external test sets, or approved generated variants. Can be saved as a baseline and executed repeatedly. |
| **Checks** *(internally: Rubric)* | A versioned set of reusable pass/fail criteria attached to a suite or task. Auto-inferred from ingested data and exposed as an editable plain-language summary ("What we'll check"). Spans **automatic/deterministic** checks (code rules, tool called, schema, no PII, infra error detection) and **AI-judged** checks (final outcome, step/tool correctness, faithfulness, multi-turn consistency). Every grade records check version + judge model. |
| **Label** | A human verdict on a Case: **Correct**, **Incorrect** (with failure reason), **System problem** (infra/timeout/driver error), or **Not sure**. Stored with author, timestamp, and provenance (*human* vs. *AI-drafted, human-approved*). |
| **Judge Trust** | Calibrated agreement between the LLM judge and human labels on a held-out split. States: *Ready to review*, *Trusted*, *Trusted (provisional)*, *Caution*, *Not trusted*. Editing a check or changing the judge model invalidates prior trust. |
| **Automation Run** | One execution of a Test Suite against an agent (with configurable repeat count, e.g., 3 runs per case) via direct endpoint, external runner/CI, or AgentScore MCP. Captures outputs, traces, model/config tags, and timestamps for comparison against baselines. |

---

## 6. End-to-End User Journey

### Stage 1: Ingestion Setup

The user chooses how to bring data in:

- **Live / connected traces:** 2-line OpenTelemetry export, guided setup via **AgentScore MCP** (the user hands a snippet/prompt to their coding agent), or direct import from **Better Stack**, **Datadog**, or similar observability tools.
- **File upload:** Drop in JSONL, CSV, Excel (`.xlsx`), or Markdown. An interactive **Field Mapper** maps columns/keys to standard fields: `input`, `expected output`, `agent output`, `retrieved context`, `run ID`, `metadata`, `tags`, and `do not import`.

Immediately after ingest, an **Ingestion Check** summarizes what arrived (record count, unique inputs, runs per input, trace depth), highlights missing fields, and states exactly which checks are enabled or disabled by what was provided.

### Stage 2: Task Recognition & Test Suite Creation

AgentScore automatically classifies ingested traces/rows into **Tasks** (showing task names, plain-language descriptions, and counts) and drafts an initial **Test Suite** plus auto-inferred **Checks** ("What we'll check", editable without forcing a rubric-authoring step). Users can:

- Rename, merge, or split Tasks.
- Enrich the suite by **importing published/external test sets** from anywhere tests live (URL, HuggingFace, GitHub, public eval benchmarks, Tricentis packs), mapped through the same field mapper and task classifier.
- **Generate draft task variants** (paraphrases, edge cases, harder constraints) based on real tasks; drafts require explicit human approval before entering the active suite.

### Stage 3: Focused Review & Plain-Language Labeling

AgentScore runs a first-pass scan and populates a focused review queue containing **only runs that failed a check or where the judge was unsure** (e.g., judge disagreed with itself across readings or conflicted with a deterministic check). Obvious passes are skipped by default, with an optional small spot-check drawer to catch silent false passes.

For each case, the user sees:

- A 1-line **"What happened"** summary and why it was flagged.
- A **plain-language step-by-step trace** that automatically collapses non-relevant/passing steps, renders each step in plain English alongside tool calls and arguments, and highlights errors.
- Side-by-side comparison (*Expected vs. Agent output* and/or *Tool/Policy output vs. Agent response*).
- Simple labeling controls:
  - **Correct**
  - **Incorrect** → select/enter **why** (reason tags + optional note)
  - **System problem** → tracked separately from agent failures (e.g., Playwright timeout, 5xx, driver crash)
  - **Not sure**

### Stage 4: Judge Calibration

Once enough cases are labeled, AgentScore runs the judge repeatedly (≥ 3x) against the labeled set, holding out ~30% so users cannot overfit by tuning against the test set. The calibration view prominently displays:

- **Trust verdict** (*Trusted*, *Trusted (provisional)*, *Caution*, *Not trusted*) with a one-sentence explanation and next action.
- **Judge Agreement (Cohen's κ)** shown directly on the card alongside **Failures caught** (fail recall), **Verdicts matched** (raw agreement), and **False alarms** (1 − fail precision / false-fail count), each with a plain-language gloss.
- One-click **"How is this worked out?"** drawer with bootstrap confidence intervals, Fleiss' κ repeatability, and the plain-language confusion matrix.
- **Disagreement explorer:** side-by-side comparison of cases where judge and human disagreed, with one-click check tweaks or label edits.

### Stage 5: AI Test Automation Run, Results & Comparison

Users execute their Test Suite automatically against the agent via:

- **Built-in Direct Endpoint Runner** (configure HTTP/chat endpoint, auth, model/config tags, and repeat count, e.g., 3x; run on demand or scheduled),
- **External Runner / CI** (Playwright, Tosca, CLI/API runs the suite and streams traces/results back), or
- **AgentScore MCP** (provides structured instructions to the user's coding/AI agent to run the suite, submit traces, inspect failures, and re-test fixes).

The **Results** view shows:

- Multi-run consistency counts (**Passed all runs**, **Failed all runs**, **Flipped**), with **System problems** separated cleanly.
- Exact pass/fail counts broken down by **Task** and by **Check** (no single rolled-up percentage).
- **Top failure patterns** (*"what to fix first"*) and a split-pane triage queue with keyboard shortcuts (*Confirm bug*, *Override: it's right*, *System problem*, *Skip / SME*) and bulk actions.
- **Saved Baselines & Comparison over time:** exact deltas (fixes, regressions, flakiness changes) across model or prompt versions.
- **Shareable Buyer Report:** read-only link or HTML/PDF export carrying both the pass/fail breakdown and the judge trust evidence.

---

## 7. Functional Requirements

Priority levels: **P0** = Phase 1 (Core Trusted Loop & Pilot Proof), **P1** = Phase 2 (Automated Execution & Scale), **P2** = Phase 3 (Team Scale & Ecosystem).

### 7.1 Ingestion Setup (`ING`)

| ID        | Requirement                                                                                                                                                                                                                                                                                                            | Priority | Evidence                                                       |
| --------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- | -------------------------------------------------------------- |
| **ING-1** | Accept OpenTelemetry (OTel) trace export directly with a 2-line setup snippet, plus an **AgentScore MCP** setup prompt that guides a user's coding agent to instrument and verify traces.                                                                                                                              | P0       | OTel landed in 8 sessions; MCP setup landed with M2Q & LGT     |
| **ING-2** | Accept file uploads in **JSONL, CSV, Excel (**`.xlsx`**), and Markdown** with an interactive field mapper supporting: `input`, `expected output`, `agent output`, `retrieved context`, `run ID`, `metadata`, `tags`, and `do not import`. Auto-detect common column names and let the user confirm/edit before ingest. | P0       | Salvation Army JSON results; non-instrumentable agents         |
| **ING-3** | Show a post-ingest **Ingestion Check**: total cases, unique inputs, runs per input, detected vs. missing fields, and exactly which checks are enabled or disabled.                                                                                                                                                     | P0       | v1 lessons ("ingestion check")                                 |
| **ING-4** | Group multiple outputs per input using `run ID` or repeated inputs. If only 1 output per input is present, still grade it and state that agent consistency cannot be measured. Suggest 3 runs in upload templates (`[ASSUMPTION]`).                                                                                    | P0       | ATA ~10% flakiness; Salvation Army non-determinism             |
| **ING-5** | Pull/import traces directly from third-party observability tools (**Better Stack**, **Datadog**, LangSmith, etc.) via API key/query filter, and support raw trace file upload (including Tosca ScratchBook logs) for agents that cannot be instrumented live.                                                          | P1       | ATA (Better Stack/ScratchBook); Aptiv, WK, LGT, Salvation Army |

**What we can check based on ingested fields:**

| Available fields | Enabled checks | Cannot check |
|---|---|---|
| `input` + `agent output` | Relevance, tone, format, PII, policy rules | Factual correctness (without expected output) |
| + `expected output` | Correctness against ground truth (Salvation Army) | Whether the agent used valid steps/sources |
| + `retrieved context` | Faithfulness to sources, context relevance (RAG) | Hidden tool use |
| + full trace / tool calls | Claimed-but-not-done errors, wrong tool args, ignored errors, loops, system/infra error separation (ATA) | Nothing material |

---

### 7.2 Task-Based Recognition (`TSK`)

| ID | Requirement | Priority | Evidence |
|---|---|---|---|
| **TSK-1** | Automatically classify ingested traces and imported rows into named **Tasks** with plain-language descriptions, example inputs, and case counts. | P0 | `how-to-win.md` ("task-based sort/aggregation"); PRD core pillar |
| **TSK-2** | Allow users to rename, merge, split, or reassign cases across Tasks. Make **Task** a first-class grouping and filter across Test Suites, Review Queues, Results, and Comparisons. | P0 | Needed to keep auto-clustering accurate and actionable |
| **TSK-3** | Surface task-level coverage and harness insights: tasks with few test cases, highest failure concentration, or highest flakiness. | P1 | ATA parking lot (prompt coverage gaps); harness evaluation |

---

### 7.3 Test Suite Creation & Plain-Language Labeling (`TST` / `LBL`)

| ID | Requirement | Priority | Evidence |
|---|---|---|---|
| **TST-1** | Automatically create a versioned **Test Suite** from classified traces or uploaded files, paired with auto-inferred editable **Checks** ("What we'll check"). Checks span **final outcome**, **steps & tool use**, and **multi-turn behavior**, typed as *automatic (deterministic)* or *AI (judged)*. Version every change and record check version + judge model on every grade. | P0 | Auto-profile landed in Tritusa, Merito, Eaton; avoids rubric jargon |
| **TST-2** | Save named Test Suites (tasks, cases, approved expected outputs, active checks) as baselines for repeat execution and run-over-run comparison. | P0 | Model/prompt regression testing (ATA, WK, Meta, Eaton) |
| **TST-3** | Import **published/external test sets** from anywhere tests can be found (direct URL, HuggingFace datasets, GitHub repos, public eval benchmarks, Tricentis curated packs) using the standard field mapper and task classifier. | P1 | PRD pillar; lowers cold-start friction |
| **TST-4** | **Generate draft task variants** based on real tasks (paraphrases, boundary/edge cases, harder constraints, negative tests). Clearly label generated cases as *Draft* and require human approval before adding them to an active baseline suite. | P1 | PRD pillar; avoids unverified synthetic bloat |
| **LBL-1** | Default the review queue to **only failed runs and judge-unsure runs** (where the judge disagreed with itself across readings or conflicted with an automatic check). Provide an optional small spot-check of passing runs to catch silent false passes. | P0 | Cuts review time; avoids slogging through obvious passes |
| **LBL-2** | Simple labeling controls on every review item: (a) mark **Correct**, **Incorrect**, **System problem**, or **Not sure**; (b) when **Incorrect**, capture **why** (quick reason chips + free-text note); (c) store **System problems** (timeouts, driver/Playwright errors, 5xx) in a separate category excluded from agent-accuracy failure rates. | P0 | ATA (~10% infra flakiness); PRD labeling spec |
| **LBL-3** | **Plain-language step-by-step trace viewer:** automatically collapses non-relevant/passing steps, displays relevant steps in plain language alongside tool calls and arguments, highlights errors inline, and shows side-by-side comparisons (*Expected vs. Agent output* or *Tool/Policy output vs. Agent response*). | P0 | v1 lessons ("plain-language trace summary"); PRD labeling spec |
| **LBL-4** | Import pre-labeled ground truth (e.g., Salvation Army's approved Q&A set), storing labeler, timestamp, and provenance (*human* vs. *AI-drafted, human-approved*). | P0 | Salvation Army; ground-truth integrity |
| **LBL-5** | Support multiple human labelers with inter-annotator agreement (Fleiss' κ) and no-account SME review/approval links (e.g., policy owners approving expected answers). | P2 | Salvation Army policy owners; team scale |

---

### 7.4 Judge Calibration (`CAL`)

| ID | Requirement | Priority | Evidence |
|---|---|---|---|
| **CAL-1** | Run the LLM judge at least 3 times per labeled case on a held-out split (`[ASSUMPTION: ~30% holdout]`) so users cannot overfit by tuning checks against the scored set. Compute **Cohen's κ** (with bootstrap CI), **Fleiss' κ** (judge repeatability across runs), **fail recall** (failures caught), **fail precision** (flags that were right / inverse of false alarms), raw agreement (**verdicts matched**), and the plain-language confusion matrix. | P0 | Internal eval session (`2026-11-04`); Workday, Eaton, DEVK |
| **CAL-2** | Display **Judge Agreement (Cohen's κ)** directly on the main calibration card alongside **Failures caught**, **Verdicts matched**, and **False alarms**, each with a plain-language explanation and an overall trust verdict (*Trusted*, *Trusted (provisional)*, *Caution*, *Not trusted*). Place bootstrap CIs, Fleiss' κ, and the full confusion matrix one click away in *"How is this worked out?"*. | P0 | Balances QA simplicity with buyer/engineer credibility |
| **CAL-3** | Provide a side-by-side **Disagreement Explorer** showing judge verdict + reasoning vs. human label + reason, with one-click check tweaks and label edits. Any edit to a check or change to the judge model invalidates prior trust until recalibrated. | P0 | Closes the loop from low κ to actionable fix |
| **CAL-4** | Trigger a clear warning when the labeled set is too small or too skewed—when the κ confidence interval spans more than one verdict band, or when either class (pass or fail) has too few cases (`[ASSUMPTION: < 10]`)—and state the concrete next action (e.g., *"Label 8 more failing cases"*). | P0 | Prevents false confidence on small/imbalanced sets |
| **CAL-5** | **Verdict thresholds** *(working assumptions to be refined from ATA & Salvation Army pilots)*: **Trusted** = holdout κ ≥ 0.80, fail recall ≥ 95%, fail precision ≥ 80%, repeatability Fleiss' κ ≥ 0.80; **Caution** = holdout κ 0.60–0.80; **Not trusted** = holdout κ < 0.60. Verdict is *firm* only when the lower bound of the κ CI clears the band; otherwise *provisional*. | P0 (tuned via pilots) | ATA experiment (`2026-12-10`) |
| **CAL-6** | **Weekly golden-set replay:** automatically re-run the fixed labeled set on a schedule or after a judge model change and alert when κ or fail recall drops. | P1 | Prevents silent judge drift |
| **CAL-7** | If any judged check uses a graded scale (e.g., 1–5) instead of pass/fail, report **Kendall's τ-b** alongside κ at the pass/fail cutoff (never Spearman's ρ or a rank metric alone). | P2 | Statistical validity for graded checks |

**Why these metrics (and not accuracy or F1):** On suites where 80–90% of cases pass, a judge that always says "pass" gets 80–90% raw agreement but **κ = 0**. Showing **κ** proves agreement beyond chance; **Failures caught (fail recall)** protects against missed bugs (ATA's core problem); **False alarms (from fail precision)** protects the review queue from noise; **Verdicts matched** keeps the headline immediately intuitive. Do not clutter the UI with specificity, balanced accuracy, F1, or MCC.

---

### 7.5 AI Test Automation Run, Results & Reporting (`RUN` / `RPT`)

| ID | Requirement | Priority | Evidence |
|---|---|---|---|
| **RUN-1** | **External Runner & AgentScore MCP:** Support external execution (Playwright, Tosca, CLI, CI pipelines) streaming traces/results into AgentScore, AND provide an **AgentScore MCP** that supplies structured instructions to the user's coding/AI agent to wire up trace ingestion, execute a Test Suite against the agent, inspect failures, and re-run after fixes. | P0 | ATA (Playwright), Salvation Army (Cortex CLI), LGT & M2Q (MCP loop) |
| **RUN-2** | **Batch Grading & Multi-Run Consistency:** Run deterministic checks on 100% of cases and LLM judges on 100% of a batch by default, showing a pre-run cost estimate (explicitly multiplying by repeat runs). For multi-run inputs, classify each case into **Passed all runs**, **Failed all runs**, **Flipped** (unstable), or **System problem** (tracked separately). | P0 | ATA (~10% flakiness, 200 prompts); Salvation Army (~2,000 questions) |
| **RUN-3** | **Built-in Direct Endpoint Runner:** Let users configure an agent HTTP/chat endpoint (URL, auth headers, request/response template, model/settings tags, repeat count defaulting to 3x) and execute created Test Suites automatically on demand or on a schedule, viewing live progress and results in AgentScore. | P1 | #1 requested feature across 6 external accounts |
| **RUN-4** | **Live Production Traffic Mode:** For continuous production traces, run deterministic checks on 100% of traffic, stratified LLM-judge sampling on 5–10% (configurable), and route escalations (judge unsure, deterministic/judge conflict, or high-severity failure types) to the review queue. | P1 | Resolves batch vs. production cost tradeoff |
| **RPT-1** | **Results Dashboard & Triage Queue:** Display exact pass/fail/flipped/system-error counts organized by **Task** and by **Check** (no single rolled-up overall percentage), **Top failure patterns** (*"what to fix first"*), and a split-pane triage queue with keyboard shortcuts (*Confirm bug*, *Override: it's right*, *System problem*, *Skip / SME*), bulk actions, and clickable multi-run pills to compare passing vs. failing runs. | P0 | ATA morning validation; Tritusa ("where did 63.4 come from?") |
| **RPT-2** | **Baseline Comparison Over Time:** Compare any Automation Run against a saved Test Suite baseline (e.g., Haiku vs. Sonnet, Prompt v1 vs. v2), showing exact fixes, regressions, new system errors, and flakiness deltas per Task and per Check. | P0 | WK, Meta, Tritusa, BearingPoint, Eaton, ATA |
| **RPT-3** | **Shareable Buyer Report:** Generate a read-only shareable link and HTML/PDF export containing the full pass/fail breakdown by Task and Check, multi-run stability, top failure patterns, and the Judge Trust evidence (explicitly noting which labeled set the trust metrics come from). | P0 | Crosses the booker/builder gap (Tritusa, BearingPoint, L'Oreal, Eaton) |
| **RPT-4** | **Product Instrumentation:** Log first ingest, task edits, test suite creation, labels entered (by verdict type), calibration runs, trust verdicts reached, automation runs, baseline comparisons, and report shares. | P0 | v1 lessons (rely on usage data, not call reactions) |
| **RPT-5** | Export graded results and confirmed bugs as JSON or CSV for downstream pipelines and issue trackers. | P1 | Salvation Army JSON workflow; QA bug filing |

---

## 8. Success Metrics

| Metric | Definition | Target |
|---|---|---|
| **ATA morning validation time** | Hours of manual review per ~200 nightly runs | Drop from 3–4 hrs to **< 30 min** (`[ASSUMPTION]`) |
| **Salvation Army grader lift** | Holdout κ, fail recall, and fail precision vs. Marcelo's hand labels on ~30 rows | Beat his current Python grader on all three |
| **Judge–human agreement (Cohen's κ)** | Per check on held-out labeled cases | **≥ 0.80** (*Trusted*), calibrated via pilots |
| **Fail recall ("Failures caught")** | Share of real failures caught by the judge | **≥ 95%** (false-pass rate ≤ 5%) |
| **Fail precision (inverse of false alarms)** | Share of judge fail flags confirmed by human | **≥ 80%** |
| **Judge repeatability (Fleiss' κ)** | Agreement of judge with itself across ≥ 3 runs on the same output | **≥ 0.80** |
| **Time to trusted judge** | First ingest to *Trusted* or *Caution* verdict | **< 2 hours** for a first-time user (`[ASSUMPTION]`) |
| **System-error separation** | Share of infra/timeout/driver failures separated from agent accuracy | Tracked from ATA pilot (~10% baseline) |
| **Report share rate & repeat runs** | % of calibrated suites that run ≥ 2 times or share a buyer report | Tracked from launch |

---

## 9. Risks, Assumptions & Open Questions

### Key Risks & Mitigations

- **Labeling burden:** Asking non-experts for ~30 careful labels is real work. *Mitigation:* focus queue strictly on failed/unsure cases, auto-collapse irrelevant trace steps, allow importing existing labels, and keep cards plain-language.
- **Non-independent ground truth:** Salvation Army's ideal answers are AI-drafted then human-approved. *Mitigation:* track label provenance (`LBL-4`) and disclose it on the report.
- **Multi-run cost multiplier:** Grading 3 outputs per case costs ~3× as much. *Mitigation:* show exact pre-run cost estimates (`RUN-2`) and let the user choose repeat count.
- **Trace data sufficiency:** ATA's OTel traces alone may lack final test-execution verification without Tosca ScratchBook logs. *Mitigation:* validate in the ATA pilot first (`ING-5` covers supplementary log upload).
- **Data residency & platform competition:** Policy text/traces may be restricted from leaving customer clouds (Snowflake), and platforms may add native grading. *Mitigation:* confirm data-boundary requirements early in pilots; differentiate on cross-platform QA workflow and proven judge trust.

### Open Questions

1. **Calibration thresholds & holdout size:** Confirm whether 30 labels (30% holdout = ~9–10 cases) produces tight enough confidence intervals in the ATA and Salvation Army pilots, or if holdout/minimum should adjust.
2. **Judge model selection:** Should AgentScore automatically pick a judge model from a different family than the agent under test to avoid self-grading bias, or let users choose?
3. **ATA data & ownership:** Confirm whether nightly Playwright test-run traces are a separate stream from existing ATA traces, whether ScratchBook logs are required, and who owns ATA agent changes in engineering.
4. **Salvation Army export:** Confirm exact format of Snowflake Cortex results JSON, retrieved context, and local trace files, and what data can leave Snowflake.
5. **MCP security & permissions:** Define what actions the AgentScore MCP can trigger autonomously (e.g., running suites against staging endpoints, uploading traces) vs. requiring user confirmation.
6. **Direct Endpoint Runner connectors:** Prioritize which agent platforms (HTTP/OpenAI-compatible, Azure Foundry, Copilot Studio, Snowflake Cortex) need first-class auth/adapter templates in Phase 2.

---

## 10. Phasing Plan

| Phase | Included Requirements | Proof Point |
|---|---|---|
| **Phase 1 (P0): Core Trusted Loop & Pilot Proof** | `ING-1` to `ING-4`, `TSK-1` to `TSK-2`, `TST-1` to `TST-2`, `LBL-1` to `LBL-4`, `CAL-1` to `CAL-5`, `RUN-1` to `RUN-2`, `RPT-1` to `RPT-4` | **ATA:** Catalin cuts morning review from 3–4 hrs to < 30 min with system errors separated, calibrated judge (*Trusted*), and nightly baseline comparison. **Salvation Army:** ~30 rows calibrated and beating Marcelo's Python grader. |
| **Phase 2 (P1): Automated Execution & Scale** | `ING-5`, `TSK-3`, `TST-3` to `TST-4`, `CAL-6`, `RUN-3` to `RUN-4`, `RPT-5` | Teams without a test driver run suites directly from AgentScore (endpoint runner), pull traces from Better Stack/Datadog, import external test sets, and approve AI-generated task variants. |
| **Phase 3 (P2): Team Scale & Ecosystem** | `LBL-5`, `CAL-7`, Tosca-native driver, compliance starter packs | Multi-reviewer QA teams and domain SMEs collaborate on ground truth without accounts; deeper Tosca ecosystem integration. |
