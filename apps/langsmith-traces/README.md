# langsmith-traces

Sends synthetic agent traces to LangSmith, so you can run its evaluators against traces whose correct verdict is already known.

Each trace is an HR-benefits agent run (LLM calls, tool calls, a final answer). The script covers 10 scenarios: 4 that should pass and 6 that should fail, including claimed success with no tool call, wrong tool arguments, ignored tool errors, PII in output, false refusals, and redundant calls.

## Setup

```bash
cd apps/langsmith-traces
cp .env.example .env   # then add your LANGSMITH_API_KEY
uv sync
```

## Run

```bash
# Send 40 traces (the default) to the agent and environment set in .env
uv run --env-file .env python send_traces.py

# Pick a size
uv run --env-file .env python send_traces.py --count 100

# Send to a named project instead (overrides the agent address in .env)
uv run --env-file .env python send_traces.py --project evaluator-test-1

# Build and write the answer key without sending anything
uv run python send_traces.py --count 20 --dry-run
```

Exit code is 1 if any upload failed. The answer key is still written so you can match what did arrive.

## Where traces go

By default, `.env` addresses traces to an agent: `LANGSMITH_AGENT_ID=default` in the `production` environment, at `LANGSMITH_ENDPOINT=https://api.smith.langchain.com`. This needs an agent-based LangSmith workspace. Do not also set `LANGSMITH_PROJECT`. The SDK rejects an agent address and a project set together, and the script stops with a clear message.

`production` is a deployed tier. Synthetic traces sent there sit beside real ones. Use `LANGSMITH_AGENT_ENVIRONMENT=local` or `--project` when that is not what you want. The `synthetic` tag and the batch ID tag let you filter them out.

## What goes to LangSmith

- A root run named `hr_benefits_agent` with a child `llm`, `tool`, or `llm` run for each step.
- Tags: `synthetic` and the batch ID.
- Metadata: `synthetic`, `batch_id`, and a short `case_ref`.

The pass or fail label, the failure mode, and the scenario name are not sent. Evaluators see only what a real agent would emit, so the test is blind.

## Answer key

Each run writes `out/manifest-<batch>.jsonl`, one row per trace:

| Field | Meaning |
|---|---|
| `run_id` | The LangSmith root run ID. Join on this. |
| `scenario_id` | Which scenario built the trace |
| `expected` | `pass` or `fail`, the ground truth |
| `failure_mode` | Null for passes, otherwise a short label |
| `rationale` | Why the label was given |

Scenario 10 (`redundant_identical_calls`) is a judgement call. The answer is correct, but it is labelled fail for repeating the same tool call four times.

## Comparing LangSmith's evaluators to the answer key

1. Send a batch with `--project` set to something new.
2. In LangSmith, attach an evaluator to that project, or run one on the batch tag.
3. Export the evaluator's verdicts (feedback) for the batch.
4. Join them to the manifest on `run_id` and compute agreement, false positives, and false negatives against `expected`.

Use a fresh `--seed` or batch for each evaluator you test, so earlier results do not leak into later ones.

## Filling a human review queue

`fill_queue.py` creates a single-run annotation queue and adds every trace from an answer key to it.

```bash
uv run --env-file .env python fill_queue.py                 # newest answer key, queue "synthetic-eval-review"
uv run --env-file .env python fill_queue.py --limit 10      # first 10 traces only
uv run --env-file .env python fill_queue.py --dry-run
```

The rubric has three items: `human_verdict` (Pass or Fail), `human_failure_type` (shown only after a Fail), and a free-text `human_note`. The instructions do not mention the answer key. Reviewer answers are saved as feedback on each run, so you can join them to the manifest on `run_id`.

Run it once per batch. It reuses the queue by name, but adding the same runs twice is not checked.

## Simulated reviewers

`simulate_reviewers.py` writes made-up reviewer answers onto the queue's traces, so you can test the export and comparison flow before real reviewers take part.

```bash
uv run --env-file .env python simulate_reviewers.py                  # 2 simulated reviewers per trace
uv run --env-file .env python simulate_reviewers.py --reviewers 3 --seed 11
uv run python simulate_reviewers.py --dry-run                        # show agreement with the key only
uv run --env-file .env python simulate_reviewers.py --undo out/synthetic-feedback-<ts>.json
```

The reviewers are imperfect on purpose. About 82% of verdicts match the answer key, and most reviewers pass the redundant-calls case, which the key labels a fail. Every entry carries `source_info` with `synthetic: true`, and a receipt in `out/` lists the feedback IDs so `--undo` can delete them. The feedback uses the same keys as real reviewers (`human_verdict`, `human_failure_type`, `human_note`), so undo it before real reviewers start on the same traces.

## Sending the same traces to Braintrust

`send_to_braintrust.py` rebuilds a batch from its answer key and logs the identical traces to a Braintrust project. The root row ID in Braintrust is the LangSmith run ID, so one answer key joins results from both platforms.

```bash
# Key from .env (BRAINTRUST_API_KEY), or from any file that has it
uv run --env-file .env python send_to_braintrust.py
uv run --env-file ../../../demo-agent/.env.braintrust python send_to_braintrust.py
uv run python send_to_braintrust.py --dry-run          # check the rebuild only

# First simulated reviewer's answers, as Braintrust human-review scores
uv run --env-file .env python simulate_reviewers.py --braintrust
```

How it maps to the LangSmith setup:

| LangSmith | Braintrust |
|---|---|
| Agent address | Project (default `My Project`, or `BRAINTRUST_PROJECT`) |
| Annotation queue | Rows flagged for review, plus the `human_verdict` and `human_failure_type` score configs |
| Rubric note | The comment on a review |
| Two simulated reviewers | One. Braintrust keeps one value per score on a row, so only the first reviewer is logged |

The script stops if the seed does not rebuild the answer key's traces. New answer keys record their seed. For older ones it assumes seed 7, or pass `--seed`.

Braintrust has no undo for the simulated scores, because they merge into each row. Every row is tagged `synthetic`.

## Automated scores

`score_traces.py` runs seven rule-based checks over each trace and posts the results to both platforms, so you can compare how scores are displayed.

```bash
uv run python score_traces.py --dry-run                                   # per-scenario table, sends nothing
uv run --env-file .env python score_traces.py --platform langsmith
uv run --env-file ../../../demo-agent/.env.braintrust python score_traces.py --platform braintrust
uv run --env-file .env python score_traces.py --undo out/scores-<ts>.json  # LangSmith only
```

The scores are `action_backed_by_tool`, `answer_matches_tool`, `tool_error_handled`, `no_sensitive_data`, `answered_when_possible`, `call_efficiency` (0 to 1) and `overall` (the lowest). A score below 1 carries a one-line reason, as the comment in LangSmith and in the review comment in Braintrust.

These are code checks, not an LLM judge, and they were written knowing the scenarios. They match the answer key on every trace, so that agreement says nothing about LangSmith's or Braintrust's own evaluators. Use them to compare how scores look, and use the answer key to grade real evaluators.

## Files

- `score_traces.py` posts rule-based scores to both platforms.
- `send_to_braintrust.py` logs the same traces to Braintrust.
- `simulate_reviewers.py` writes synthetic reviewer answers, with an undo for LangSmith.
- `fill_queue.py` creates the review queue and fills it from an answer key.
- `send_traces.py` is the generator and sender. Scenarios are plain functions, so add one by writing a new builder and listing it in `SCENARIOS`.
- `out/` holds the answer keys and is gitignored.
