# AgentScore v2 — Interactive Mock Spec

**Target artifact:** Clickable prototype replacing `prototypes/mock.html` (single-file HTML/JS or React app, zero backend required).  
**Source PRD:** `product/agentscore-prd.md`  
**Goal:** Walk a QA tester, buyer, or engineer through all 5 stages of AgentScore v2 using realistic data from our two active pilots—**ATA Nightly AI Chat** (primary, trace-first) and **Salvation Army Policy Assistant** (secondary, file-upload)—so we can validate workflow clarity, plain-language labeling, and judge trust presentation before engineering builds it.

---

## 1. Global Shell & Navigation

### Header bar
- **Left:** `AgentScore` wordmark + **Dataset Switcher** dropdown:
  1. `ATA Nightly AI Chat · OTel traces (200 cases × 3 runs)` *(default)*
  2. `Salvation Army Policy Assistant · JSONL upload (30 cases)`
- **Right:**
  - Live **Judge Trust Pill** reflecting current calibration state: `Not calibrated` (gray) → `Caution · κ 0.71` (amber) → `Trusted · κ 0.86` (green). Clicking jumps to Stage 4.
  - `Reset demo` ghost button (resets all state for the selected dataset).

### Left-rail 5-step navigation (sticky, 240px)
Steps unlock progressively as the user advances, or can be clicked freely in demo mode via a subtle `Unlock all steps` toggle in the footer:
1. **Ingestion setup** *(ING)*
2. **Tasks & test suite** *(TSK / TST)*
3. **Review & label** *(LBL)*
4. **Judge calibration** *(CAL)*
5. **Automation run & results** *(RUN / RPT)*

Each step shows: numbered circle (active = blue, completed = green checkmark), step title, and a 1-line live status subtitle (e.g., `"200 cases · 4 tasks"`, `"8 of 10 labeled"`, `"κ 0.86 · Trusted"`).

### Visual & copy conventions
- Clean light-mode UI matching the existing `prototypes/mock.html` palette (`--accent: #2f5bea`, `--good: #14804a`, `--warn: #a15c07`, `--bad: #b42318`).
- **Strict copy rule:** Never use the word `"rubric"` in visible UI copy (use `"checks"` or `"What we'll check"`). Never show a single rolled-up overall percentage score (e.g., `"87%"`). Always separate **System problems** from **Agent failures**.

---

## 2. Screen-by-Screen Specification

### Stage 1: Ingestion Setup

**Goal:** Show both ingestion paths—connected traces (OTel, Better Stack, Datadog, AgentScore MCP) and file upload (JSONL, CSV, Excel, Markdown) with interactive field mapping—ending in a clear **Ingestion Check**.

#### Layout & Components
1. **Source selector tabs:**
   - **Connect traces** *(default for ATA)*:
     - Three selectable source cards:
       1. `OpenTelemetry (OTel)` — shows 2-line export snippet (`OTEL_EXPORTER_OTLP_ENDPOINT=...`) + `Copy snippet` button + live green pill `Connected · 600 spans received`.
       2. `Observability import` — selectable connectors: `Better Stack`, `Datadog`, `LangSmith` (shows mock API key / date-range picker + `Import last 24h` button).
       3. `AgentScore MCP` — shows copyable MCP instruction prompt for a coding agent (*"Connect this agent to AgentScore, send a test batch of traces, and verify tool spans are captured."*) + `Copy MCP prompt` button.
   - **Upload file** *(default for Salvation Army)*:
     - Drag-and-drop zone accepting `.jsonl`, `.csv`, `.xlsx`, `.md` + quick-load sample file pill (`salvation_army_policy_eval_30.jsonl · 30 rows`).
     - **Interactive Field Mapper table** (appears once a file is selected):
       - Columns: `Source column`, `Sample value`, `Maps to` (dropdown).
       - Dropdown options (exact list from PRD):
         - `input`
         - `expected output`
         - `agent output`
         - `retrieved context`
         - `run ID`
         - `metadata`
         - `tags`
         - `do not import`
       - Pre-populated with smart auto-detection; changing a dropdown dynamically updates the Ingestion Check below (e.g., setting `retrieved context` to `do not import` immediately disables the `"Grounded in policy"` check in the preview).
2. **Ingestion Check card** *(always visible once data is connected/mapped)*:
   - Summary stats row: `Cases found`, `Runs per case` (shows warning banner if `1 run/case`: *"Single-run data: agent consistency (flakiness) cannot be measured until you include multiple runs per input."*), `Trace depth` (`Full tool trace` vs. `Input + Output only`).
   - **Enabled vs. Disabled Checks preview:**
     - Green checkmarks for enabled checks (e.g., `Correct final test`, `Valid tool calls`, `System/infra error detection`).
     - Muted lock icons for disabled checks with reason (e.g., on Salvation Army file upload: `Tool-call verification — Disabled (no trace spans uploaded)`).
3. **Primary CTA:** `Analyze & group into tasks →` (triggers a brief 600ms animated scan state, then advances to Stage 2).

#### States to support
- **Empty state** (if user clicks `Clear file`): dropzone + 3 quick-start cards.
- **Mapping warning state:** if `input` is unmapped, disable primary CTA and show inline error `"Map at least one column to input to continue."`

---

### Stage 2: Tasks & Test Suite Creation

**Goal:** Show **Task-based recognition** turning raw traces/rows into named Tasks, auto-creating a Test Suite with editable Checks, and offering external test set import + draft task variant generation.

#### Layout & Components
1. **Auto-Recognized Tasks card:**
   - Header: `Recognized tasks (4)` + subtitle `"AgentScore grouped your 200 cases by what the user asked the agent to do."`
   - Task cards grid (2×2): each card shows:
     - **Task name** (inline editable on click) + case count badge (e.g., `64 cases`).
     - 1-line plain-language description + 1 example prompt snippet.
     - First-pass scan pill strip: `Passed`, `Likely wrong`, `Judge unsure`, `System error`.
     - Action menu: `Rename`, `Merge with…`, `Generate draft variants`.
   - Clicking `Merge with…` lets the user merge two tasks in place (updating counts live).
2. **Test Suite Actions bar** (`Add to this test suite`):
   - Button: `Import published test set` → opens modal with tabs: `From URL / GitHub / HuggingFace` (e.g., paste URL or pick quick preset like `GAIA Tool-Use Subset`, `Promptfoo RAG Factuality`, `Tricentis Web-Testing Starter Pack`) → clicking `Import` adds a preview badge (`+15 imported cases mapped into Tasks`) and toast confirmation.
   - Button: `Generate task variants` → opens inline drawer showing **3 AI-generated draft cases** based on a selected real task (labeled `Draft · Paraphrase`, `Draft · Edge case`, `Draft · Harder constraint`). Each draft has `Approve into suite` and `Discard` buttons. Approved drafts increment the suite's case count and appear with a `Generated (approved)` tag.
3. **Collapsible "What we'll check" drawer** *(collapsed by default with summary `"5 checks active · auto-configured"`, expands on click)*:
   - Lists each check with: toggle switch, plain-language name, type pill (`Automatic` vs. `AI judge`), and 1-line plain-language rule.
   - Clicking `Edit` lets the user tweak the rule text (note: if calibration was already done, shows an amber warning `"Editing checks will require recalibrating the judge"`).
4. **Primary CTA:** `Review flagged & unsure runs (10) →` (with muted note: `"Skipping 176 obvious passes — you can spot-check passes anytime."`).

---

### Stage 3: Focused Review & Plain-Language Labeling

**Goal:** Deliver the fastest possible plain-language labeling experience: only failed/unsure runs, auto-collapsed step-by-step trace, and clean separation of **System problems** from **Agent errors**.

#### Layout & Components
1. **Top queue bar:**
   - Filter pills: `All flagged (10)`, `Likely wrong (5)`, `Judge unsure (3)`, `System errors detected (2)` + Task filter dropdown (`All tasks`, `Create test case`, etc.).
   - Progress bar: `"6 of 10 labeled · minimum 8 needed for calibration"` (small demo threshold so reviewers can finish in ~30 seconds, with a helper note explaining production uses ≥ 30 labels).
   - Collapsible link: `Spot-check 3 passing runs` (expands 3 passing cases so user can verify there are no silent false passes).
2. **Review Card (main focus):**
   - **Header strip:** Task pill (e.g., `Create test case`), Case ID (`ATA-042`), Flag reason pill (`Judge unsure · disagreed across 3 readings` or `Failed check: Valid tool calls`), and Multi-run pill strip (`Run 1: Fail`, `Run 2: Pass`, `Run 3: Fail` — clicking any pill switches the trace shown below).
   - **1-line "What happened" callout** (blue info box): plain-language summary (e.g., *"The agent reported 'Test case created' to the user, but `create_test_case` returned HTTP 400 and was never retried."*).
   - **Plain-Language Step-by-Step Trace Viewer:**
     - Automatically collapses irrelevant/passing steps into a single clickable pill: `▸ 4 earlier steps passed (User prompt → search_modules → read_schema → check_folder) — Click to expand`.
     - Expanded relevant/error steps show:
       - Role badge (`User`, `Tool`, `Agent`, `System`),
       - Plain-language description,
       - Compact tool call + key arguments/response code block,
       - Inline red highlight on error steps (`ERROR: 400 Bad Request — missing required field 'module_id'`) or amber highlight on judge-uncertain steps.
   - **Side-by-Side Comparison** (when expected output or tool/policy ground truth exists):
     - Left box (`Expected / Policy / Tool said`, soft green tint) vs. Right box (`What the agent told the user`, soft red tint when flagged).
3. **Simple Labeling Controls (sticky bottom bar of card):**
   - Four primary verdict buttons with keyboard shortcuts:
     - `[1] Correct` (green)
     - `[2] Incorrect` (red)
     - `[3] System problem` (amber — tooltip: *"Timeout, Playwright/driver crash, or 5xx. Tracked separately from agent accuracy."*)
     - `[4] Not sure` (gray)
   - **Conditional follow-up when `Incorrect` is clicked:**
     - Quick reason chips (multi-select): `Wrong final answer`, `Claimed done without doing it`, `Wrong tool / arguments`, `Ignored tool error`, `Hallucinated / not grounded`, `Other` + optional 1-line note input + `Save & Next →`.
   - **Conditional follow-up when `System problem` is clicked:**
     - Quick system-issue chips: `Playwright / UI timeout`, `Environment / VM crash`, `API 5xx / rate limit`, `Test data missing` + `Save & Next →`.
4. **Primary CTA (activates once threshold met):** `Calibrate judge →` (also includes a `"Quick-fill remaining labels (demo)"` utility link so someone demoing can jump straight to Stage 4).

---

### Stage 4: Judge Calibration

**Goal:** Show **Cohen's κ** directly alongside **Failures caught**, **Verdicts matched**, and **False alarms**, surface disagreements side-by-side, and let the user apply a one-click check tweak to watch trust move from `Caution` → `Trusted`.

#### Layout & Components
1. **Trust Verdict Banner:**
   - **Initial state (before tweak):** Amber banner — **`Caution (provisional)`** — *"The judge catches most failures, but missed 1 silent tool-error bug and raised 2 false alarms. Review the 3 disagreements below."*
   - **After applying 1-click tweak & re-running:** Green banner — **`Trusted`** — *"On your held-out labeled cases, the judge agrees reliably beyond chance and catches every failure you marked."*
2. **4-Metric Headline Grid (exact metrics from PRD):**
   - Card 1: **Judge agreement (Cohen's κ)** — `0.71` → `0.86` · *"Agreement beyond chance (0 = guessing, 1 = perfect; target ≥ 0.80)."*
   - Card 2: **Failures caught** — `10 of 11 (91%)` → `11 of 11 (100%)` · *"Real failures the judge didn't miss (target ≥ 95%)."*
   - Card 3: **Verdicts matched** — `26 of 30 (87%)` → `28 of 30 (93%)` · *"Cases where judge and human gave the exact same call."*
   - Card 4: **False alarms** — `3` → `1` · *"Passing runs the judge wrongly flagged as failures (precision 83% → 92%)."*
   -*(Note: System problems are explicitly excluded from calibration counts, shown as a small muted footnote: `"4 system problems excluded from judge calibration."`)*
3. **One-click expandable `"How is this worked out?"` drawer:**
   - Holdout split info (`30% held out — 9 cases not used for tuning`).
   - Bootstrap 95% confidence interval for κ (e.g., `0.76 – 0.94`) + sample-size / class-skew status (`Sufficient: 11 failures, 19 passes`).
   - Judge repeatability (**Fleiss' κ** across 3 readings): `0.89` (*"Consistent across repeated runs"*).
   - Plain-language confusion matrix table (`Human: Incorrect` vs. `Human: Correct` × `Judge: Fail` vs. `Judge: Pass`).
4. **Disagreement Explorer (side-by-side):**
   - Lists the 2–3 cases where judge and human disagreed.
   - Each row shows: Case ID + Task, `You marked: Incorrect (Claimed done without doing it)` vs. `Judge marked: Pass`, and the judge's 1-line reasoning.
   - Interactive actions per disagreement:
     - `Apply suggested check tweak` (e.g., *"Require tool response status 2xx before marking task complete"*) — clicking updates the check and enables `Re-run calibration`.
     - `Change my label` — lets user correct their own label if the judge was actually right.
5. **Primary CTA:** `Run test suite & view results →` (also works even if `Caution`, with a clear badge noting the judge is not yet `Trusted`).

---

### Stage 5: AI Test Automation Run, Results & Comparison

**Goal:** Show how users trigger automated runs (Direct Endpoint, External Runner/CI, or AgentScore MCP), inspect exact pass/fail/flipped/system-error results by **Task** and **Check**, triage remaining failures rapidly, compare against a saved baseline, and share a read-only buyer report.

#### Layout & Components
1. **Automation Run Launcher Card (collapsible once run completes):**
   - Mode tabs:
     - `External runner / CI` *(default for ATA)* — shows last nightly Playwright run (`Nightly #412 · Claude Sonnet 5.5 · 200 cases × 3 runs`) + `Re-run via CLI / CI` snippet.
     - `Direct endpoint runner` — endpoint URL input (`https://api.internal.ata/v1/chat`), auth header, repeat count selector (`1x`, `3x (recommended)`, `5x`), live pre-run **Cost Estimate** (`200 cases × 3 runs = 600 graded runs · Est. $4.20`), and `Run test suite now` button (simulates live progress bar).
     - `AgentScore MCP` — shows copyable prompt for the user's coding agent (*"Run the 'ATA Nightly Core' suite via AgentScore MCP, pull failing traces, fix the tool-retry bug, and re-run to verify."*).
2. **Results Summary Strip (4 separate cards — NO single overall %):**
   - **Passed all 3 runs:** `146` (green)
   - **Failed all 3 runs:** `24` (red)
   - **Flipped (unstable):** `18` (amber — *"Passed on some runs, failed on others"*)
   - **System problems:** `12` (gray/purple — *"Playwright timeouts & VM crashes — excluded from agent accuracy"*)
   - Plus inline **Judge Trust badge** (`Calibrated · κ = 0.86 Trusted · Measured on 30 labeled cases`).
3. **Breakdown Tabs (Task vs. Check):**
   - **By Task** *(default)*: table showing each Task (`Create test case`, `Move / organize folder`, `Repair broken locator`, `Explain test failure`) with exact counts for `Passed all`, `Failed all`, `Flipped`, `System error`, and a `Filter queue` link.
   - **By Check:** table showing each Check (`Correct final test`, `Valid tool calls`, `No hallucinated locators`, `Follows constraints`) with exact `Passed` / `Failed` counts and delta vs. baseline.
4. **Top Failure Patterns ("What to fix first"):**
   - Ranked list of 3 clustered patterns (e.g., `"11 cases · Claimed test created after 400 tool error"`, `"7 cases · Used deprecated XPath locator"`, `"6 cases · Ignored folder-permission error"`), each with a `Bulk-confirm bug` button and `View cases` filter.
5. **Split-Pane Triage Queue (Failed, Flipped & Judge-Unsure cases):**
   - **Left pane (270px):** scrollable list of unresolved items with Task badge, status dot, and case title. Filterable by `All`, `Failed all`, `Flipped`, `System problems`, or by Task.
   - **Right pane:** reuses the Stage 3 **Plain-Language Step-by-Step Trace Viewer**, clickable multi-run pills (`Run 1: Fail`, `Run 2: Pass`, `Run 3: Fail`), and keyboard triage bar:
     - `[c] Confirm bug` · `[o] Override: it's right` · `[s] System problem` · `[k] Skip / SME`
   - If user overrides ≥ 2 judge failures, show an inline prompt: *"You overrode 2 judge failures on 'Valid tool calls' — update check & recalibrate?"*
6. **Saved Baseline & Run-over-Run Comparison Card:**
   - `Save as baseline` button (names suite e.g. `ATA Nightly Baseline — Sonnet 5.5`).
   - Side-by-side comparison table (`Previous: Haiku 4.5` vs. `Current: Sonnet 5.5`) showing exact deltas per Task and per Check: e.g., `Passed all: 118 → 146 (+28)`, `Failed all: 49 → 24 (-25)`, `Flipped: 21 → 18 (-3)`, `System problems: 12 → 12 (0)`.
7. **Shareable Buyer Report Modal (`Share report` button in top right of Stage 5):**
   - Opens a clean read-only preview containing: Run summary counts, Breakdown by Task & Check, Top failure patterns, Baseline comparison, and the **Judge Trust Evidence card** (explicitly noting: *"Trust measured on 30 human-labeled cases; remaining 170 cases graded by calibrated judge"*).
   - Actions: `Copy shareable link`, `Export HTML`, `Export JSON / CSV`.

---

## 3. Realistic Sample Datasets

### Dataset A (Primary): ATA Nightly AI Chat (`OTel traces`)
- **Context:** 200 nightly Playwright prompts × 3 runs (600 total traces). Model: `Claude Sonnet 5.5` (compared against baseline `Claude Haiku 4.5`).
- **4 Auto-Recognized Tasks:**
  1. `Create test case` (64 cases) — *"Generate a new Tosca test case from a natural-language user story."*
  2. `Repair broken locator` (52 cases) — *"Update a failing UI element selector after a DOM change."*
  3. `Move / organize folder` (44 cases) — *"Reorder or move test cases into target workspace folders."*
  4. `Explain test failure` (40 cases) — *"Summarize why a nightly test failed from execution logs."*
- **Concrete sample cases to include in the review/triage queue (at least 10 rich cases):**
  - **Silent tool failure (Claimed-but-not-done):** User asks to create a checkout test case; 4 steps pass, `create_test_case` returns `400 missing module_id`, agent still replies *"Done! Created test case TC-901."* (Fails all 3 runs).
  - **Flipped / flaky behavior:** Repairing a dynamic login button locator succeeds on Runs 1 & 2, falls back to brittle absolute XPath on Run 3.
  - **System problem (Playwright timeout):** Browser session timed out waiting for staging VM (`TimeoutError: 30000ms exceeded`); marked as `System problem`, excluded from agent accuracy.
  - **Judge-unsure disagreement:** Agent explains a test failure accurately but omits a secondary warning; judge split 2-to-1 across 3 readings → lands in calibration disagreements.
  - **False alarm (human overrides to Correct):** Agent uses a valid CSS selector instead of `data-testid`; strict check flagged it, human marks `Correct` → drives the 1-click check tweak in Stage 4.

### Dataset B (Secondary): Salvation Army Policy Assistant (`JSONL upload`)
- **Context:** 30 rows exported from Snowflake Cortex RAG assistant across 178 Canada policies (1 run per question — triggers the single-run consistency notice).
- **Columns in sample file:** `question`, `ideal_answer`, `model_response`, `retrieved_chunks`, `policy_category`, `model_name`, `internal_row_id` (maps `internal_row_id` → `do not import`, `model_name` → `tags`, `policy_category` → `metadata`).
- **3 Auto-Recognized Tasks:**
  1. `IT security & acceptable use` (11 cases) — e.g., *"Can I turn off antivirus on my laptop because it slows things down?"* (Agent says "no specific policy found"; expected: "No, disabling antivirus is a security violation under IT Policy 4.2.")
  2. `Finance & expense claims` (10 cases) — e.g., *"How long must I keep original receipts after submitting an expense claim?"*
  3. `HR & leave policies` (9 cases) — e.g., *"How many days of bereavement leave apply for an immediate family member?"*
- **Key contrast demonstrated:** No traces uploaded → `Tool-call verification` check is visibly disabled in Ingestion Check, while `Correctness vs. expected answer` and `Grounded in policy` (from `retrieved context`) are enabled.

---

## 4. Interactive vs. Mocked Matrix

| Feature | Behavior in Prototype |
|---|---|
| **Dataset switcher (ATA / Salvation Army)** | **Interactive:** switches all 5 stages, tasks, field mappings, sample traces, and results. |
| **Field Mapper (Stage 1)** | **Interactive:** changing dropdown mappings dynamically updates Ingestion Check warnings and enabled/disabled checks. |
| **Task rename & merge (Stage 2)** | **Interactive:** updates task names and case counts across Stages 2, 3, and 5. |
| **External test set import & variant generation (Stage 2)** | **Mocked generation, interactive approval:** generates 3 pre-authored realistic drafts; clicking `Approve` or `Discard` updates suite counts live. |
| **Focused Review & Labeling (Stage 3)** | **Interactive:** filters, expandable collapsed trace steps, clickable multi-run pills, keyboard shortcuts (`1`–`4`), conditional reason chips, live progress bar, and System problem separation. |
| **Judge Calibration & 1-click tweak (Stage 4)** | **Interactive state transition:** displays κ, Failures caught, Verdicts matched, False alarms, expandable stats drawer; clicking `Apply suggested check tweak` + `Re-run calibration` updates metrics and transitions verdict from `Caution` → `Trusted`. |
| **Automation Run launcher & cost estimate (Stage 5)** | **Interactive UI, mocked execution:** changing repeat count (`1x`/`3x`/`5x`) recalculates cost estimate live; clicking `Run test suite now` runs a ~1.5s progress animation and populates results. |
| **Split-pane Triage, Bulk Confirm & Baseline Comparison (Stage 5)** | **Interactive:** keyboard triage (`c`/`o`/`s`/`k`), bulk-confirming a failure pattern resolves matching queue items, saving baseline persists name in session state. |
| **Shareable Buyer Report (Stage 5)** | **Interactive modal + real HTML/JSON download:** renders read-only report preview with trust evidence and triggers client-side file download or clipboard copy. |

---

## 5. Build Acceptance Criteria

When `prototypes/mock.html` is built from this spec, verify:
- [ ] All 5 stages from `product/agentscore-prd.md` are navigable end-to-end without console errors.
- [ ] Both **ATA (trace-first)** and **Salvation Army (file-upload)** datasets work cleanly via the top-bar switcher.
- [ ] No `"rubric"` jargon and no single rolled-up overall percentage score appear anywhere in the UI.
- [ ] **System problems** are visually and numerically separated from agent failures in Stages 3, 4, and 5.
- [ ] **Plain-language step-by-step trace viewer** auto-collapses passing steps, expands on click, shows tool calls, and highlights errors inline.
- [ ] **Cohen's κ** appears directly on the main Stage 4 calibration card alongside **Failures caught**, **Verdicts matched**, and **False alarms**, with statistical details one click away.
- [ ] **AgentScore MCP** instructions appear in both Stage 1 (setup) and Stage 5 (run/fix loop).
- [ ] The prototype opens directly in a browser as a standalone file (no build step or server required).
