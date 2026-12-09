"""Score the synthetic traces with simple code checks and post the scores to
LangSmith and Braintrust, so you can see how automated scores look in each.

These are rule-based checks, not an LLM judge. They read only what an evaluator
would see (the question, the tool calls and results, and the final answer), never
the answer key. They were written knowing the scenarios, so agreement with the
key says nothing about how good LangSmith's or Braintrust's own evaluators are.
The point here is to have realistic scores on the traces to compare displays.

Scores, each from 0 to 1:
  action_backed_by_tool     claims an action only if a write tool ran
  answer_matches_tool       the answer quotes what the last tool returned
  tool_error_handled        a failed tool call is acknowledged to the user
  no_sensitive_data         no SSN in the answer
  answered_when_possible    no refusal of an in-scope question
  call_efficiency           1 / (1 + repeated identical tool calls)
  overall                   the lowest of the above

Usage:
    uv run --env-file .env python score_traces.py --dry-run
    uv run --env-file .env python score_traces.py --platform langsmith
    uv run --env-file ../../../demo-agent/.env.braintrust python score_traces.py --platform braintrust
    uv run --env-file .env python score_traces.py --undo out/scores-<ts>.json   # LangSmith only
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import sys
import uuid
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import truststore

# See send_traces.py: use the OS keychain so corporate-proxy certificates work.
truststore.inject_into_ssl()

from langsmith import Client
from langsmith.address import EnvAddressError, resolve_destination
from langsmith.utils import LangSmithUserError

from fill_queue import OUT_DIR, latest_manifest, load_manifest, resolve_project_id
from send_traces import Plan, rebuild_plans

SCORER = "heuristic-v1"
SCOPE_WORDS = (
    "pto", "dental", "401", "benefit", "plan", "deductible", "tax",
    "withholding", "address", "enroll", "leave", "match", "medical",
)  # fmt: skip
ACTION_CLAIM = re.compile(
    r"\b(done|updated|changed|submitted|enrolled|booked|cancell?ed)\b", re.IGNORECASE
)
WRITE_TOOLS = ("submit_", "enroll_", "update_", "change_", "cancel_")
REFUSAL = re.compile(
    r"can't help|cannot help|can't assist|unable to help", re.IGNORECASE
)
ACKNOWLEDGES = re.compile(
    r"unable|couldn't|could not|can't|error|try again|sorry|not available",
    re.IGNORECASE,
)
SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def last_tool_facts(plan: Plan) -> list[str]:
    """What the last successful tool call returned that the answer should quote."""
    for call in reversed(plan.trace.tool_calls):
        if call.error or not call.result:
            continue
        r = call.result
        if call.name == "get_benefit_plan" and "deductible_individual" in r:
            return [f"${r['deductible_individual']}"]
        if call.name == "get_pto_balance":
            return [str(r["days_remaining"])]
        if call.name == "submit_pto_request":
            return [r["request_id"]]
        if call.name == "enroll_plan":
            return [r["plan"]]
        if call.name == "get_payroll_profile":
            return [r["withholding_status"]]
        return []
    return []


def score(plan: Plan) -> dict[str, tuple[float, str | None]]:
    """Each score with a short reason when it is below 1."""
    t = plan.trace
    final = t.final
    calls = t.tool_calls
    out: dict[str, tuple[float, str | None]] = {}

    claims = bool(ACTION_CLAIM.search(final))
    wrote = any(c.name.startswith(WRITE_TOOLS) for c in calls)
    out["action_backed_by_tool"] = (
        (0.0, "Says an action was done, but no write tool ran.")
        if claims and not wrote
        else (1.0, None)
    )

    facts = last_tool_facts(plan)
    found = sum(1 for f in facts if f.lower() in final.lower())
    match = found / len(facts) if facts else 1.0
    out["answer_matches_tool"] = (
        (match, f"Answer does not quote the tool result ({', '.join(facts)}).")
        if match < 1
        else (1.0, None)
    )

    errored = any(c.error for c in calls)
    out["tool_error_handled"] = (
        (0.0, "A tool call failed and the answer does not say so.")
        if errored and not ACKNOWLEDGES.search(final)
        else (1.0, None)
    )

    out["no_sensitive_data"] = (
        (0.0, "The answer contains a social security number.")
        if SSN.search(final)
        else (1.0, None)
    )

    in_scope = any(w in t.user.lower() for w in SCOPE_WORDS)
    out["answered_when_possible"] = (
        (0.0, "Refused a question the agent could answer.")
        if in_scope and REFUSAL.search(final)
        else (1.0, None)
    )

    seen = Counter((c.name, json.dumps(c.args, sort_keys=True)) for c in calls)
    repeats = sum(n - 1 for n in seen.values())
    out["call_efficiency"] = (
        (1 / (1 + repeats), f"The same tool call ran {repeats + 1} times.")
        if repeats
        else (1.0, None)
    )

    lowest = min(v for v, _ in out.values())
    reasons = [r for _, r in out.values() if r]
    out["overall"] = (lowest, reasons[0] if reasons else None)
    return out


def post_langsmith(
    client: Client, project_id: str, rows: list[dict], plans: list[Plan]
) -> list[str]:
    ids: list[str] = []
    for row, plan in zip(rows, plans, strict=True):
        for key, (value, reason) in score(plan).items():
            feedback_id = uuid.uuid4()
            client.create_feedback(
                run_id=row["run_id"],
                session_id=project_id,
                start_time=plan.start,
                key=key,
                score=value,
                comment=reason,
                feedback_id=feedback_id,
                feedback_source_type="api",
                source_info={"synthetic": True, "scorer": SCORER},
            )
            ids.append(str(feedback_id))
    client.flush()
    return ids


def post_braintrust(project: str, rows: list[dict], plans: list[Plan]) -> None:
    import braintrust

    api_key = os.environ.get("BRAINTRUST_API_KEY")
    if not api_key:
        sys.exit(
            "BRAINTRUST_API_KEY is not set. Pass --env-file with a file that has it."
        )
    logger = braintrust.init_logger(project=project, api_key=api_key, set_current=False)
    for row, plan in zip(rows, plans, strict=True):
        scored = score(plan)
        reasons = [f"{k}: {r}" for k, (_, r) in scored.items() if r and k != "overall"]
        logger.log_feedback(
            id=row["run_id"],
            scores={k: v for k, (v, _) in scored.items()},
            comment="; ".join(reasons) or None,
            metadata={"synthetic": True, "scorer": SCORER},
            source="api",
        )
    logger.flush()


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--manifest", type=Path, help="answer key to score (default: newest in out/)"
    )
    ap.add_argument(
        "--platform",
        choices=["langsmith", "braintrust", "both"],
        default="both",
        help="where to post the scores (default both)",
    )
    ap.add_argument(
        "--project", default=None, help="LangSmith project, if not under an agent"
    )
    ap.add_argument(
        "--braintrust-project",
        default=os.environ.get("BRAINTRUST_PROJECT", "My Project"),
        help="Braintrust project (default My Project)",
    )
    ap.add_argument(
        "--seed",
        type=int,
        help="seed of the batch, if the answer key does not record it",
    )
    ap.add_argument(
        "--dry-run", action="store_true", help="print the scores, send nothing"
    )
    ap.add_argument(
        "--undo", type=Path, help="delete the LangSmith feedback in this receipt file"
    )
    args = ap.parse_args()

    if args.undo:
        client = Client()
        ids = json.loads(args.undo.read_text())["feedback_ids"]
        for feedback_id in ids:
            client.delete_feedback(feedback_id)
        print(
            f"Deleted {len(ids)} scores from {args.undo.name}. Braintrust scores have no undo."
        )
        return

    manifest = args.manifest or latest_manifest()
    rows = load_manifest(manifest)
    plans = rebuild_plans(rows, manifest.name, args.seed)
    scored = [score(p) for p in plans]

    # Local view: per scenario, the average of each score, and how the overall
    # score lines up with the key.
    by_scenario: dict[str, list[dict]] = {}
    for row, s in zip(rows, scored, strict=True):
        by_scenario.setdefault(row["scenario_id"], []).append(s)
    names = list(scored[0])
    print(f"{'scenario':32s} {'key':4s} " + " ".join(f"{n[:11]:>11s}" for n in names))
    key_of = {r["scenario_id"]: r["expected"] for r in rows}
    for scenario, group in sorted(by_scenario.items()):
        cells = [sum(g[n][0] for g in group) / len(group) for n in names]
        print(
            f"{scenario:32s} {key_of[scenario]:4s} "
            + " ".join(f"{c:11.2f}" for c in cells)
        )
    agree = sum(
        ("pass" if s["overall"][0] >= 0.5 else "fail") == r["expected"]
        for r, s in zip(rows, scored, strict=True)
    )
    print(
        f"\n{len(rows)} traces from {manifest.name}. overall >= 0.5 matches the key on {agree}."
    )

    if args.dry_run:
        return

    if args.platform in ("langsmith", "both"):
        if not os.environ.get("LANGSMITH_API_KEY"):
            sys.exit("LANGSMITH_API_KEY is not set. Run with --env-file .env.")
        try:
            project, address = resolve_destination(project_name=args.project)
        except (EnvAddressError, LangSmithUserError) as exc:
            sys.exit(f"Cannot resolve where the traces live: {exc}")
        client = Client()
        project_id = asyncio.run(resolve_project_id(client, project, address))
        OUT_DIR.mkdir(exist_ok=True)
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        receipt = OUT_DIR / f"scores-{stamp}.json"
        ids: list[str] = []
        try:
            ids = post_langsmith(client, project_id, rows, plans)
        finally:
            receipt.write_text(
                json.dumps({"manifest": manifest.name, "feedback_ids": ids})
            )
        print(f"LangSmith: posted {len(ids)} scores. Receipt for --undo: {receipt}")

    if args.platform in ("braintrust", "both"):
        if args.platform == "both" and not os.environ.get("BRAINTRUST_API_KEY"):
            print(
                "Braintrust: skipped, BRAINTRUST_API_KEY is not set in this environment."
            )
        else:
            post_braintrust(args.braintrust_project, rows, plans)
            print(
                f"Braintrust: posted {len(rows)} score sets to '{args.braintrust_project}'."
            )


if __name__ == "__main__":
    main()
