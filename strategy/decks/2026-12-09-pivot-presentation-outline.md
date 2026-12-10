# AgentScore v2 pivot deck: outline

Matches `strategy/decks/2026-12-09-pivot-presentation.pptx` (13 slides, exec/live format, Tricentis template). If the deck changes, update this file.

Sources: `strategy/2026-12-04-what-we-learned-first-attempt.md` (lessons), `product/v2-prd.md` (scores, personas, steps, phase 1 scope), `discovery/customer-feedback-log.md` and session notes (evidence).

---

## 1. Cover
- **Layout:** Title Slide
- **Title:** AgentScore v2 pivot
- **Subtitle:** Trusted rubric and batch grading, December 2026

## 2. Two scores
- **Layout:** Comparison
- **Title:** AgentScore v2 separates agent score and rubric trust
- **Agent score:** answers how well the agent performed. Example: 42 of 50 answers passed your rubric. Flags inconsistency across repeated runs (6 of 50 changed). v1 produced this number without proving it was right.
- **Rubric trust:** answers whether to believe the agent score. Example: judge agreed on 27 of 30 checked answers. Reports zero false passes against human labels. Running the agent waits because both pilots already automate it.
- **Sources:** PRD section 1 (the two scores, "Rubric trust is the new core of v2"), PRD section 2 (pilots already automate the run step).

## 3. Five lessons from v1
- **Layout:** 2_Title Only (table)
- **Title:** Five lessons from v1 shape what we build next
- **Columns:** what we learned | what it means for v2 | confidence

| What we learned | What it means for v2 | Confidence |
|---|---|---|
| Evals are hard to trust | Make labeled ground truth (30+ cases) first-class; report rubric trust separately from agent score | Medium |
| Trace-only misses agents | Accept file exports (JSONL, CSV, Excel, Markdown) alongside OTel; keep the MCP loop for builders | High |
| Most teams test by hand | Ship trusted batch grading first for ready pilots; follow with a prompt-batch scenario runner | High |
| Buyer is rarely the builder | Make every flow work for the validator alone, export a shareable report, and instrument usage | Low |
| Users want us to decide what to measure | System drafts the rubric by default; keep every criterion, weight and threshold overridable | High |

- **Sources:** lessons doc, one section per row.

## 4. v1 features landed on calls
- **Layout:** 2_Title Only (table)
- **Title:** Four v1 features landed on calls, but usage stayed low
- **Subhead:** Every positive signal was a call reaction; 1 of 6 invited accounts signed in by Nov 4 (low confidence, hand-entered)
- **Rows:** root-cause attribution (11 of 16 external sessions; no usage proof), two-line OpenTelemetry (8 sessions; limits at L'Oreal, New Vision, Eaton Foundry), auto-built profile (Tritusa, Merito, Eaton; Eaton asked to override), coding-agent MCP loop (LGT Financial and Tritusa; only where the user owns the agent)
- **Sources:** lessons doc, "What landed on calls" and "usage limit" sections.

## 5. Unverified scores push teams back to manual checks
- **Layout:** Two Content Background with title
- **Title:** Unverified scores push teams back to manual checks
- **Left panel:** ATA scored 93, which felt too high to our own team. Workday, Eaton, Tritusa and DEVK asked how to trust the judge. Experts converge on 30+ labeled ground-truth cases.
- **Right:** ATA spends 3-4 hours every morning checking ~200 nightly runs. Task completed does not mean the test passed (10% flaky). Salvation Army improvises a grader on coding credits each time. Recurring ask in 3 external and 2 internal sessions.
- **Sources:** lessons doc (trust section); PRD section 2 (ATA internal session 2026-12-03, Salvation Army 2026-12-07).

## 6. Manual comparison and batch running are separate gaps
- **Layout:** Comparison
- **Title:** Manual comparison and batch running are separate gaps
- **How teams test today:** L'Oreal compares answers to query results by hand. DEVK exports prompts from Tosca and measures manually. Meta has no agent QA function; Aptiv uses human review. ATA and Salvation Army automate running, then stall on grading.
- **Separate ask: run a batch:** v1 replaced only comparison, and only on live traffic. L'Oreal asked twice to run 10-15 test prompts. Workday asked where the tests were in the demo. 6 accounts asked for on-demand batch runs.
- **Sources:** lessons doc ("Most teams test by hand"); customer-feedback-log.

## 7. Trace-only tools miss agents teams still must test
- **Layout:** Two Content_and Subheader
- **Title:** Trace-only tools miss agents teams still must test
- **Subhead:** v2 keeps OTel traces as best-case input and adds file upload for managed platforms
- **Left:** Aptiv runs managed Gemini, Dialogflow and NL2SQL with no traces. Wolters Kluwer FAB blocks teams from adding trace endpoints. Tritusa has SAP Joule and Copilot Studio with no path today. Salvation Army tests Snowflake Cortex via JSON exports.
- **Right:** Where users own the agent, OTel and MCP still win. LGT Financial liked agents reading scores via MCP to fix and retest. v2 accepts JSONL, CSV, Excel and Markdown files alongside OTel. Each input level states clearly what it can and cannot check.
- **Sources:** lessons doc (trace section); PRD inputs I1, I2.

## 8. System drafts the rubric; experts override
- **Layout:** Two Content Background with title
- **Title:** System drafts the rubric; experts override
- **Left panel:** Knowing what to measure was the top message at Workday and WK. BearingPoint wants criteria to defend agents to clients. Eaton wants one standard; LGT wants ship-readiness governance.
- **Right:** Aptiv runs its own evals practice; Meta has a 95% target. Eaton asked early to override inferred criteria. Every default stays overridable: criteria, weights, thresholds. PRD synthesis: system drafts, user decides, calibration checks.
- **Sources:** lessons doc (rubric section); PRD section 6 synthesis.

## 9. Target personas and their jobs to be done
- **Layout:** 2_Title Only (table)
- **Title:** Target personas and their jobs to be done
- **Columns:** persona | who | job to be done | phase 1 scope

| Persona | Who | Job to be done | Phase 1 scope |
|---|---|---|---|
| Validator (primary) | Non-expert tester (Catalin at ATA, Marcelo at Salvation Army) | Check this batch of results quickly, and tell me which few I need to look at. | Every flow works for the validator alone |
| Buyer / manager (secondary) | Person who asked for the eval and has to defend the result | Give me something I can forward that shows how good the agent is and why to believe it. | Read-only shareable report with trust evidence |
| Builder (later) | Person who owns and changes the agent | Tell me what to fix. | Stays on v1 root-cause advice and MCP loop |

- **Footnote:** Because the buyer is rarely the person who connects an agent, the validator runs the workflow end to end and exports the report for the buyer.
- **Sources:** PRD section 3 (users and jobs), lessons doc ("The person on the call isn't the person who connects the agent").

## 10. Four steps to two plain scores
- **Layout:** 2_Title Only (table)
- **Title:** Four steps turn agent outputs into two plain scores
- **Steps:** 1. Bring examples (file, traces or test export; 3 runs per question suggested). 2. Draft rubric (code checks and LLM criteria; user edits; under 2 hours end-to-end). 3. Label by hand (30 cases minimum; 30% holdout). 4. Grade and report (100% of batch with cost estimate; trusted if kappa >= 0.80 and recall >= 95%).
- **Footnote:** Cohen's kappa shown as agreement beyond chance, plus confusion matrix. All verdict thresholds will be set from ATA and Salvation Army pilot data.
- **Sources:** PRD section 6 (journey A to G) and the `[ASSUMPTION]` flags in the PRD. The thresholds are assumptions, not validated.

## 11. Grading ships first because both pilots have a driver
- **Layout:** Comparison
- **Title:** Grading ships first because both pilots have a driver
- **Phase 1 slice (now):** ATA and Salvation Army already automate the run step. Follows build-in-reverse: grading first, automation second. Includes file ingest, rubric drafting, calibration, batch grading. Exports a shareable report with plain-language trust metrics.
- **Deferred and open tension:** scenario runner asked for in 7 sessions across 6 accounts. Deferred to a later phase; L'Oreal, Meta, Aptiv and DEVK wait. Out of scope: test generation, Tosca driver, fleet scoring. Phase 2 items: escalation queue, live sampling, before/after diff.
- **Sources:** PRD sections 4 and 9; lessons doc ("Trace grading" and "Most teams test" sections).

## 12. Two pilots decide whether the pivot works
- **Layout:** 2_Title Only (table)
- **Title:** Two pilots decide whether the pivot works
- **Rows:**
  - ATA pilot (internal): morning check drops from 3-4 hours to minutes (under 30 min); 10% flaky cases may need P0 handling.
  - Salvation Army pilot: ~30 rows labeled; beat Python grader on kappa, recall, precision; need baseline; Cortex export unconfirmed.
  - Key failure modes: users refuse 30 labels, low repeatability, or data-residency blocks; 3x repeat grading cost; single-tester pilots.
- **Footnote:** P0 instrumentation logs ingest, rubric drafts, labels, calibration runs, verdicts, batch runs and shared reports so v2 rests on usage.
- **Sources:** PRD section 10 (risks) and the Phase 1 proof points.

## 13. Q and A
- **Layout:** Q and A
