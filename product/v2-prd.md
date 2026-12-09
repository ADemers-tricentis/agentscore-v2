# AgentScore v2 PRD

Status: draft for review. Source notes: `strategy/agentscore-v2-strategy.md`, `strategy/how-to-win.md`, `strategy/2026-12-04-what-we-learned-first-attempt.md`, and the discovery logs.

## 1. Summary

AgentScore v2 helps a person build a rubric they can trust, then uses it to grade an AI agent's output at scale.

It walks the user through four steps:

1. Bring examples of the agent's work in any form: a file, traces, or a test export.
2. Draft a rubric, which is the list of things "good" means for this agent.
3. Label a small set of examples by hand, so we can check whether the AI judge agrees with the user.
4. Grade everything with the rubric, and report how far the user can trust that grading.

Two scores come out of this, and the product must never blur them:

| Score | Question it answers | Plain-language form |
|---|---|---|
| **Agent score** | How well is the agent doing? | "42 of 50 answers passed your rubric. Of the questions you ran more than once, 6 gave a different result the next time." |
| **Rubric trust** | Can I believe the agent score? | "On the 30 answers you checked yourself, the judge agreed with you on 27. It never passed an answer you failed." |

Rubric trust is the new core of v2. v1 had the agent score but could not show that it was correct.

## 2. Problem and evidence

**The problem.** People who test agents cannot tell if an automated grade is right, so they check by hand. That cancels the point of automating.

| Evidence | Source |
|---|---|
| ATA's tester spends 3-4 hours every morning checking about 200 nightly results by hand. "Task completed" does not mean the test is correct. About 10% of cases fail for flaky reasons. | Internal ATA session, 2026-12-03 |
| Salvation Army automates asking about 178 policies. Grading is "the biggest struggle." He uses a developer coding tool, on credits meant for the agent, and it improvises the grader each time. | Salvation Army, 2026-12-07 |
| Our own ATA score of 93 "feels too high." The judge is not fully repeatable. Agreed method: a manually labeled set of 30 or more traces. | Internal session 2026-11-04, in the v1 lessons doc |
| Buyers ask the same question in different words: Workday "why trust the judge," Eaton ground truth, Tritusa where 63.4 came from, DEVK sample size. | v1 lessons doc |
| "Know whether the output is correct without a person checking every run" is a recurring ask in 3 external and 2 internal sessions. | Feedback logs |
| Most teams test by hand or not at all. | L'Oreal, DEVK, Meta, v1 lessons doc |

**Why now.** The two pilots we can start this month (ATA, Salvation Army) already automate the run step. They are stuck at grading and review.

## 3. Users and jobs

| User | Who | Job |
|---|---|---|
| **Validator** (primary) | The tester who answers "did the agent do the right thing?" Catalin (ATA), Marcelo (Salvation Army). Not an AI expert. | "Check this batch of results quickly, and tell me which few I need to look at." |
| **Booker / manager** (secondary) | The person who asked for the evaluation and has to defend the result. | "Give me something I can forward that shows how good the agent is and why to believe it." |
| **Builder** (later) | The person who owns the agent. | "Tell me what to fix." (Root-cause advice from v1 stays, outside this PRD's scope.) |

The booker is often not the person who connects the agent (v1 lessons). Every flow must work for the validator alone, and every result must be shareable with a manager.

## 4. Goals and non-goals

**Goals for the first iteration**

1. A first-time, non-expert user can create a rubric and reach a "trusted" or "not yet trusted" verdict on it in one sitting. [ASSUMPTION: the target is under 2 hours including labeling. Not backed by any session.]
2. The product shows measured agreement between the judge and the user, corrected for chance (Cohen's κ, shown in plain words), not a claim of accuracy.
3. Work from the data people actually have, with traces as the best case and not a requirement.
4. Cut routine manual checking to a short list of cases that need a human.

**Non-goals for now**

- Generating test questions or scenarios. `how-to-win.md` ranks test creation lowest in return. Both pilots already have questions.
- Running the agent ourselves (scenario runner), adversarial runs, synthetic data. See phase 2.
- Industry compliance packs, fleet-level scoring across many agents.
- Tosca as a driver or Tosca-native input. Phase 2.
- Root-cause advice and the coding-agent fix loop. They stay as shipped in v1 and are not redesigned here.

## 5. Concepts

- **Case**: one unit of agent work. Fields: input, output, optional expected answer, optional retrieved context, optional tool calls, optional trace, optional tags (model, temperature, run date).
- **Rubric**: a versioned list of criteria. Each criterion has a plain-language definition, a pass/fail test, and at least one example of each.
- **Criterion types**: *deterministic* (code check, such as a tool was called, no PII, format valid) or *judged* (LLM judge reads the case).
- **Label**: a human verdict on a case, pass or fail per criterion, with who gave it and when. Labels from a person and labels drafted by AI are stored differently. See section 9.
- **Calibration**: running the judge on labeled cases and comparing it to the labels.
- **Rubric states**: *Draft*, *Calibrating*, *Trusted*, *Caution*, *Not trusted*. Editing a criterion or changing the judge model moves a rubric back to *Calibrating*.

## 6. User journey

**A. Bring data.** The user drops in a file or connects traces. We show what we found (how many cases, which fields) and what is missing for which checks. Example: "No tool calls found, so we can't check whether the agent really did what it said."

**B. Describe the agent.** We draft the agent's purpose, success criteria, and failure modes from the data. The user edits them. (Auto-drafted, editable profiles landed in v1 sessions with Tritusa, Merito, and Eaton.)

**C. Draft the rubric.** We propose criteria with plain-language definitions and examples. The user keeps, edits, deletes, or adds. We mark each criterion deterministic or judged.

**D. Label a sample.** We pick a spread of cases (see L4) and ask in plain language: "You asked X. The agent did Y. The output was Z. Was this right? If not, what should have happened?" Minimum 30 labeled cases. [ASSUMPTION: 30 comes from the 11-04 session. Whether it is enough for stable agreement numbers is not established.]

**E. Calibrate.** The judge runs on the labeled cases several times. We show how well the judge agrees with the user beyond chance (κ), what share of real failures it caught, how many of its flags were right, how consistent it is, the cases where it disagreed, and a suggested fix for each criterion that disagrees (clearer definition, a new example). The user edits and reruns until the verdict is good enough or they stop.

**F. Evaluate.** Run the rubric on the full set. Deterministic checks cover every case. Judged criteria cover the cases chosen by the rules in 7.5.

**G. Review and report.** The user sees which cases passed, which failed, which need a human, and why. The same report carries the trust evidence from calibration (κ, fail recall, fail precision, the confusion matrix), because the booker who receives it never sees the calibration screen. A read-only report is shareable with the booker.

## 7. Functional requirements

Priority: **P0** is the first iteration, **P1** follows soon after, **P2** is later.

### 7.1 Ingest

| ID  | Requirement                                                                                | Priority | Evidence                                          |
| --- | ------------------------------------------------------------------------------------------ | -------- | ------------------------------------------------- |
| I1  | Accept JSONL, CSV, Excel, and Markdown with a column or field mapping the user confirms.   | P0       | Strategy notes; Salvation Army's results are JSON |
| I2  | Accept existing OpenTelemetry traces as in v1.                                             | P0       | v1 on-ramp landed in 8 sessions                   |
| I3  | After ingest, show what arrived, which fields are missing, and which checks that disables. | P0       | v1 lessons, "ingestion check"                     |
| I4  | Support a trace file upload for agents we cannot instrument.                               | P1       | Aptiv, Wolters Kluwer, LGT, Salvation Army        |
| I5  | Import Tosca results (for example the ScratchBook log).                                    | P1       | ATA; DEVK expected a Tosca module                 |
| I6  | Read screenshots or observe the screen to extract input and output.                        | P2       | Strategy notes. No customer asked.                |
| I7  | Accept several outputs for one input, grouped by a run column or by repeated rows, and show how many runs each input has. A file with one output per input is still graded, and the product says the agent's consistency cannot be measured from it. The template for a questions-only file includes a run column and asks the user to run each question more than once. [ASSUMPTION: 3 runs is the suggested number, and the user chooses.] | P0 | ATA: about 10% of nightly cases fail for flaky reasons, and a model swap once turned the suite red. Salvation Army: "testing non-deterministic responses is challenging." |

**What we can infer without traces.** My answer to the open question in the notes:

| Available                        | What we can check                                                                                                            | What we cannot check                                              |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| Input + output                   | Relevance, tone, format, PII, policy rules                                                                                   | Whether the answer is correct, unless there is an expected answer |
| Input + output + expected answer | Correctness against ground truth (Salvation Army's case)                                                                     | Wheth er the agent got there honestly (for example by guessing)   |
| Above + retrieved context        | Faithfulness to sources, context relevance (RAG)                                                                             | Hidden tool use                                                   |
| Tool calls or a full trace       | Claimed-but-not-done failures, wrong tool arguments, ignored errors, redundant calls, which v1 root-cause analysis relies on | Nothing material                                                  |

Other signals worth capturing when present: latency, token counts, model and settings tags. They enable cost comparison later.

### 7.2 Rubric creation

| ID  | Requirement                                                                                                                 | Priority | Evidence                                                         |
| --- | --------------------------------------------------------------------------------------------------------------------------- | -------- | ---------------------------------------------------------------- |
| R1  | Draft agent profile and rubric criteria from the ingested data. Every part is editable.                                     | P0       | Profile landed in Tritusa, Merito, Eaton                         |
| R2  | Each criterion has a plain-language definition, a deterministic or judged type, and example pass and fail cases.            | P0       | Tritusa advice: map each behavior to an eval with a clear rubric |
| R3  | Rubrics are versioned. Every score records the rubric version and the judge model.                                          | P0       | "Judge is not fully repeatable"; model changes broke ATA's suite |
| R4  | Start from an archetype template (RAG policy assistant, tool-using workflow agent, chat assistant) instead of a blank page. | P1       | v1 lessons: organize around archetypes                           |
| R5  | Policy owners or domain experts can review and approve expected answers without an account. [OPEN: link or invite?]         | P1       | Salvation Army wanted policy owners to approve                   |

### 7.3 Labeling

| ID  | Requirement                                                                                                                                     | Priority | Evidence                                           |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------- | -------- | -------------------------------------------------- |
| L1  | Plain-language labeling card as in journey step D. Pass or fail, plus an optional note.                                                         | P0       | v1 lessons, "labeling flow in plain language"      |
| L2  | Import an existing labeled file (for example Salvation Army's approved question set).                                                           | P0       | Salvation Army                                     |
| L3  | Store every label with the labeler, the date, and its source: *human* or *AI-drafted, human-approved*.                                          | P0       | Salvation Army ideal answers are AI-drafted        |
| L4  | Sample cases to label so the set covers failure types, not only the common cases. Spread by criterion, input type, and any known failure label. | P0       | Notes: stratified                                  |
| L5  | Show labeler agreement when two people label the same cases.                                                                                    | P2       | Real-world need once teams share the labeling work |

### 7.4 Calibration and trust

| ID  | Requirement                                                                                                                                                                                                                                                                                    | Priority             |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| T1  | Run the judge on the labeled set at least 3 times. Report per criterion: **Cohen's κ** against the human labels with a bootstrap confidence interval, raw agreement, **fail recall** (share of real failures caught, the inverse of the false-pass rate), **fail precision** (share of the judge's fail flags that the human agreed with), and the **confusion matrix in plain words** ("caught 5 of 6 real failures, cleared 22 of 24 real passes"). The matrix is the source. The rates are derived from it, and we do not also show specificity, balanced accuracy, or F1. Report repeatability as **Fleiss' κ** across the runs, not as "% same verdict".                                                                                 | P0                   |
| T2  | Hold out part of the labeled set that the user cannot tune against, so an improved agreement number is not just fitting. [ASSUMPTION: for example the last 30% of labels.]                                                                                                                     | P0                   |
| T3  | Give a verdict per rubric: *Trusted*, *Caution*, *Not trusted*, with the reason in one sentence and the next action ("label 15 more cases of the refusal type").                                                                                                                               | P0                   |
| T4  | Show the disagreements side by side so the user can fix the rubric or correct their own label.                                                                                                                                                                                                 | P0                   |
| T5  | Show a warning when the labeled set is too small or too skewed for the verdict to mean much. Trigger it on the κ confidence interval (it spans more than one verdict band) or when one class has too few labeled cases for a rate to mean much [ASSUMPTION: fewer than 10 of either pass or fail, since 5 real failures makes recall jump in steps of 20 points], not only on the case count.                                                                                                                                                                                                   | P0                   |
| T6  | Report a plain-language explanation of every number. κ appears as "agreement beyond chance" (0 means no better than guessing, 1 means perfect), fail recall as "failures it catches", and fail precision as "flags that were right". The symbols and the formulas sit one click away.                                                                                                                                                                                                                | P0                   |
| T7  | Verdict thresholds. [ASSUMPTION for review: *Trusted* = κ of 0.80 or more on the holdout, fail recall of 95% or more (false-pass rate of 0 to 5%) across all labeled cases, fail precision of 80% or more, repeatability κ of 0.80 or more. *Caution* = holdout κ from 0.60 to 0.80. Below 0.60, *Not trusted*. The bands follow the common Landis and Koch convention, which is not a product standard.] The verdict is *firm* only when the lower bound of the κ confidence interval also clears the threshold. Otherwise it shows as *provisional*, with the number of extra labels needed. Set all numbers from the ATA and Salvation Army pilots, not from guesses. | P0, set after pilots |
| T8  | If a judged criterion outputs a graded score (for example 1 to 5), also report **Kendall's τ-b** against the human scores, plus κ at the pass/fail cutoff. Never use a rank metric alone. | P2 |

**Why κ and not only raw agreement.** Pass rates will usually be high. On a set that is 80% pass, a judge that always says "pass" agrees with the human 80% of the time, but its κ is 0. Another example: 90% agreement with 68% expected by chance gives κ of about 0.69. Raw agreement stays in the report, because users understand it.

**Which metric for what:**

| Metric | Use | Phase |
|---|---|---|
| Cohen's κ | Judge vs. human, per criterion. Also a person's grader or script vs. the same labels (Salvation Army's Python grader). | 1 |
| Fleiss' κ | Judge vs. itself across repeated runs. Later, two human labelers (L5). | 1 |
| Fail recall (1 minus the false-pass rate) | The costly direction: real failures the judge missed. | 1 |
| Fail precision | The other direction: fail flags a human disagreed with. Low precision fills the review queue (E3, E4) with false alarms, and users stop trusting the flags. | 1 |
| Confusion matrix, in plain words | The source for the rates above. Shown as counts, not as specificity or balanced accuracy. | 1 |
| Accuracy, specificity, balanced accuracy, F1, MCC | Not shown. Accuracy is raw agreement, which misleads when most cases pass. F1 hides which error the judge makes. MCC is hard to explain to a non-expert. κ plus the matrix covers both needs. | n/a |
| Kendall's τ-b | Graded scores only. Handles ties and small samples better than Spearman's ρ. | 2 |
| Spearman's ρ | Not used. If a rank metric is needed, use τ-b. | n/a |

**Limits.** Rank metrics measure association, not agreement: a judge that is always 20 points too harsh still ranks perfectly. κ drops when nearly every case passes or fails, even if the judge is good, so the report also shows the confusion matrix and the pass rate. On a holdout of about 10 cases the κ interval is very wide, so most first-time verdicts will be *provisional*. That is the honest result, and T5 says what to do next.

**Why recall and precision are separate from κ.** A judge that passes bad answers hides the problems the user cares about. The ATA case, where all 200 prompts say "completed", shows it. A high overall agreement can still hide it. Precision catches the opposite failure: a judge that flags too much, so the review queue fills with false alarms. Worked example: 30 labeled cases, 6 real failures, the judge catches 5 and wrongly flags 2 passes. Accuracy is 90%, which looks strong, but recall is 83% and precision is 71%. Those two are what the user needs to see.

### 7.5 Evaluation

The notes propose: deterministic checks on 100% of runs, an LLM judge on a stratified 5-10%, human review on all escalations plus a weekly golden-set replay.

**Conflict to resolve: sampling does not fit batch testing.** ATA runs 200 prompts, so 5-10% means 10-20 judged cases. Salvation Army has about 2,000 questions and wants all of them graded against ideal answers. Sampling is a cost control for live production traffic, not for a test batch. My proposal:

| Mode | Deterministic | LLM judge | Human |
|---|---|---|---|
| **Batch run** (test suites, question sets) | 100% | 100% by default, with a cost estimate before the run and a sample option | Cases that are escalated |
| **Live traffic** (traces from production) | 100% | Stratified 5-10%, configurable [OPEN: rate] | Escalated cases and a golden replay |

| ID  | Requirement                                                                                                                                                                                                       | Priority |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| E1  | Run deterministic criteria on every case.                                                                                                                                                                         | P0       |
| E2  | Run judged criteria on a full batch, with a cost estimate shown first. The estimate multiplies by the number of outputs per input, so 3 runs costs about 3 times one run.                                          | P0       |
| E3  | Escalation rules: send a case to a human when the judge is unsure, when criteria conflict, when a deterministic check and the judge disagree, or when it matches a failure type the user flagged.                 | P1       |
| E4  | Review queue for escalated cases, using the same labeling card. Reviewer answers feed back into the labeled set.                                                                                                  | P1       |
| E5  | Stratified judge sampling for live traffic.                                                                                                                                                                       | P1       |
| E6  | Weekly golden-set replay: rerun the fixed labeled set and alert when agreement drops, for example after a judge model change.                                                                                     | P1       |
| E7  | Mark flaky infrastructure failures (timeouts, driver errors) separately from agent wrong answers, if the data shows the difference. [OPEN: ATA reports about 10% flaky cases, so this may be a P0 need for them.] | P1       |
| E8  | Before and after comparison between two runs (model, settings, or release).                                                                                                                                       | P1       |
| E9  | When an input has more than one output, grade each output and split the questions into three groups: passed every run, failed every run, and flipped. The agent score is the average pass rate across runs, and the report shows each run's score as the range. Flipped questions are marked unstable and are not counted as flat failures. | P0 |

These repeats measure the agent, and they stay separate from the judge repeats in T1. T1 re-runs the judge on one fixed output to see whether the judge wobbles. E9 runs the agent on one fixed input to see whether the agent wobbles. A question that fails once and passes the next time is a different finding from one that fails every time, and merging the two numbers would hide which one moved.

### 7.6 Reporting

| ID  | Requirement                                                                                                                     | Priority | Evidence                                                               |
| --- | ------------------------------------------------------------------------------------------------------------------------------- | -------- | ---------------------------------------------------------------------- |
| RP1 | Report with the agent score, the rubric trust verdict, and the evidence behind that verdict: κ with its range, fail recall, fail precision, and the confusion matrix in plain words, per criterion. Each criterion's failure count is annotated with its calibration numbers. Plus the cases needing review. | P0 | v1 lessons: explain every score. The shared report (RP2) is the only thing a booker sees, so the evidence has to travel with the score. |
| RP2 | Read-only shareable link or export (HTML or PDF) that a booker can forward. It includes everything in RP1, including the trust evidence. | P0 | Tritusa, BearingPoint, L'Oreal, Eaton; Tritusa's HTML save failed live |
| RP3 | Confidence interval or "too few cases" warning on every score.                                                                  | P0       | DEVK asked per-eval intervals                                          |
| RP4 | Export results as JSON or CSV so the user's own pipeline can use them.                                                          | P1       | Salvation Army's results are a JSON file                               |

When a question was run more than once, the report also shows each run's score and how many questions flipped (E9). That range is the agent's variance. It is not part of the trust evidence, and it is not a confidence interval for the judge.

The trust evidence on the report is measured on the labeled cases only. The rest of the run has no human label, so κ, recall, precision, and a confusion matrix cannot be computed for it, and the report says which cases the numbers come from. What the full run can show is the judge's own verdicts: how many cases failed each criterion.

### 7.7 Product instrumentation

Log first ingest, first rubric draft, labels entered, calibration runs, verdicts reached, evaluation runs, shared reports, and manual checks replaced. v1 conclusions rested on call reactions and not usage. v2 must not repeat that. **P0.**

## 8. Success metrics

| Metric | Definition | Target |
|---|---|---|
| Time to a trusted rubric | From first upload to a *Trusted* or *Caution* verdict | [ASSUMPTION] under 2 hours for a first-time user |
| Judge-human κ on the holdout | Cohen's κ per criterion, with its confidence interval, on real pilot data | Set from pilots (see T7) |
| Fail recall and fail precision | Per criterion, across all labeled cases | Set from pilots (see T7) |
| Judge repeatability | Fleiss' κ across repeated judge runs on the same output | Set from pilots (see T7) |
| Agent consistency | Share of questions that flip across repeated agent runs, on pilot data | Tracked from the first file that has repeats. No target until we see one. |
| ATA morning validation time | Hours of manual checking per night's results | From 3-4 hours to minutes. The session agreed on "minutes", with no number. [ASSUMPTION: under 30 min] |
| Salvation Army agreement with hand labels | κ, fail recall, and fail precision of AgentScore vs. his hand labels on about 30 rows, and the same three for his Python grader vs. the same labels | Higher κ, higher fail recall, and higher fail precision than the Python grader. [OPEN: need his baseline.] |
| Share rate | Reports shared by link or export | Tracked from launch |
| Return use | Users running a second evaluation with the same rubric | Tracked from launch |

## 9. Risks and assumptions

- **Labels are the product's cost.** Asking a non-expert for 30 careful labels is a real burden. If users won't label, trust can't be shown. Mitigation: plain-language cards, reuse of labels they already have, and a low minimum. Test early with Catalin and Marcelo.
- **Ground truth may not be independent.** Salvation Army's ideal answers were drafted by AI, then approved by one tester. Agreement with them partly measures agreement with another AI. L3 records provenance, and the report should say which kind of ground truth the verdict used.
- **Repeats multiply the cost.** A file with 3 outputs per question costs about 3 times as much to grade. The cost estimate (E2) has to show the multiplier before the run, and the user chooses how many runs to grade.
- **The judge may not be repeatable enough to be trusted.** If repeatability is low even after rubric edits, the honest verdict is *Not trusted*, and the product has to be comfortable showing it.
- **Tension between "accessible to non-experts" and "calibration."** The product needs to hide the statistics and keep the honesty. T6 and the plain-language report carry this.
- **Reach.** Agents we cannot instrument (Snowflake Cortex, Copilot Studio, Google-managed) need file upload (I1, I4) to work. Whether Salvation Army's Cortex output can be exported in a usable format is unconfirmed.
- **Data restrictions.** Policy text and traces may not be allowed to leave the customer. Not asked in the Salvation Army session.
- **Single-pilot risk.** Both pilots are one tester each, and budget and ownership are unknown (Salvation Army). ATA is internal.
- **Snowflake or other platforms could build grading in.** Not discussed. Watch.

## 10. Phasing

| Phase | Scope | Proof point |
|---|---|---|
| **1: Trusted rubric** | I1-I3, I7, R1-R3, L1-L4, T1-T7, E1-E2, E9, RP1-RP3, instrumentation | ATA: validation cycle with Catalin ends with a verdict and a shorter morning check. Salvation Army: ~30 rows labeled, graded, compared to his Python grader, shown in the January session. |
| **2: Operate it** | E3-E8, I4-I5, R4-R5, RP4, L5, T8 | Rubric stays trusted over weeks without re-labeling everything. |
| **3: Reach and generate** | Scenario runner on user-supplied prompt batches, which also runs each question several times (I7 only ingests repeats), Tosca as driver, I6, test-bank generation | Teams without a driver can run and grade in one tool. |

Order follows `how-to-win.md` ("build in reverse"): comparison and grading first, automation second, test creation last. Both pilots already have a driver, so we start at grade and review.

## 11. Where my notes disagree with each other or with the evidence

1. **Sampling (5-10% judge) vs batch testing.** Resolved above by mode. Needs your confirmation.
2. **Strategy notes say "rubric first."** `how-to-win.md` **says result comparison has the highest return.** I treat comparison as the payoff of a trusted rubric: without trust, a comparison between runs is not worth much. So the rubric comes first and comparison follows at E8. If you think comparison should ship in phase 1, move E8.
3. **v1 lessons say auto-assigned profiles are the core algorithm. v2 notes say the user builds the rubric.** I use both: the system drafts, the user decides, and calibration checks the result.
4. **"Not requiring an AI expert" vs 30 labeled cases.** The labeling burden works against this. See risks.
5. **Opinionated score.** The notes say AgentScore gives "an opinionated score of how well the rubric worked". I named that *Rubric trust* and kept it apart from the agent score. If you want one number, say so, but I recommend against merging them.

## 12. Open questions

1. Is 30 labels the right minimum, and who sets the verdict thresholds in T7 (κ bands, fail-recall and fail-precision limits, how wide a confidence interval is acceptable, and the minimum count per class)? Proposal: set them from the ATA and Salvation Army pilots. A holdout of 10 gives wide intervals, so should the holdout be larger than 30%?
2. Can we get Salvation Army's results JSON, retrieved context, and a trace sample out of Snowflake? What data can leave?
3. Who owns the ATA agent in engineering, and what approvals does Colwell need for trace export?
4. Do we draft the judge model ourselves or let users choose? A different judge model than the agent's, to avoid self-grading, is probably wise. [ASSUMPTION]
5. Should a judge sampling rate for live traffic default to 5% or 10%, and should it adjust automatically when agreement drops?
6. How should we treat flaky infrastructure failures (ATA, about 10%)? Separate state, or a deterministic criterion? E9 covers questions whose answers flip. It does not cover timeouts and driver errors.
7. Name and presentation of the two scores: "agent score" and "rubric trust" are working names.
8. Cost: who pays for judged evaluation on 2,000 cases? What does a batch run cost per case, and what does it cost when each question was run 3 times?
9. How do labels from policy owners (R5) enter without an account or a heavy setup?
10. Will any judged criterion output a graded score instead of pass/fail? If not, T8 (Kendall's τ-b) can be dropped.
11. Is the labeled set a first-class, shared object that also serves our own internal benchmark (v1 lessons suggest yes)? What do we build once for both?
12. How many times should a user run each question? The suggestion is 3, and the user chooses. Is 3 enough to call a question stable?
