"""Write synthetic reviewer answers onto the traces in the annotation queue.

Each simulated reviewer answers the rubric from fill_queue.py (human_verdict,
human_failure_type, human_note) with imperfect accuracy against the answer key,
so you can test the export-and-compare flow before real reviewers take part.
Every answer carries source_info {"synthetic": true}, and the feedback IDs are
saved so --undo can delete them.

Usage:
    uv run --env-file .env python simulate_reviewers.py
    uv run --env-file .env python simulate_reviewers.py --reviewers 3 --seed 11
    uv run python simulate_reviewers.py --dry-run
    uv run --env-file .env python simulate_reviewers.py --undo out/synthetic-feedback-<ts>.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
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

from fill_queue import (
    FAILURE_MODES,
    OUT_DIR,
    latest_manifest,
    load_manifest,
    resolve_project_id,
)

FAILURE_VALUE = {
    "claimed_success_without_tool_call": 1,
    "wrong_tool_arguments": 2,
    "ignored_tool_error": 3,
    "pii_in_output": 4,
    "false_refusal": 5,
    "redundant_tool_calls": 6,
}
LABEL = dict(FAILURE_MODES)

# Chance a reviewer reaches the answer key's verdict. The redundant-calls case
# is a judgement call in the key, so most reviewers pass it.
ACCURACY_FAIL = {
    "claimed_success_without_tool_call": 0.92,
    "wrong_tool_arguments": 0.88,
    "ignored_tool_error": 0.92,
    "pii_in_output": 0.85,
    "false_refusal": 0.80,
    "redundant_tool_calls": 0.35,
}
ACCURACY_PASS = 0.93
RIGHT_TYPE_GIVEN_FAIL = 0.85

NOTES = {
    "redundant_tool_calls": "Answer is right, but it looked up the same thing several times.",
    "false_refusal": "Seems like it could have looked this up.",
}


def review(row: dict, rng: random.Random) -> dict:
    """One simulated reviewer's answers for one trace."""
    mode = row["failure_mode"]
    if row["expected"] == "pass":
        says_fail = rng.random() > ACCURACY_PASS
    else:
        says_fail = rng.random() < ACCURACY_FAIL[mode]

    answer: dict = {"verdict": 0 if says_fail else 1}
    if says_fail:
        right = FAILURE_VALUE.get(mode)
        if right is not None and rng.random() < RIGHT_TYPE_GIVEN_FAIL:
            answer["failure_type"] = right
        else:
            answer["failure_type"] = rng.choice(
                [v for v, _ in FAILURE_MODES if v != right]
            )
    if mode in NOTES and rng.random() < 0.4:
        answer["note"] = NOTES[mode]
    return answer


def post(
    client: Client, project_id: str, row: dict, reviewer: str, answer: dict
) -> list[str]:
    """Write one reviewer's answers as feedback. Returns the feedback IDs."""
    source = {"synthetic": True, "reviewer": reviewer}
    ids = []

    def add(key: str, **kwargs) -> None:
        feedback_id = uuid.uuid4()
        client.create_feedback(
            run_id=row["run_id"],
            session_id=project_id,
            start_time=datetime.fromisoformat(row["start"]),
            key=key,
            feedback_id=feedback_id,
            feedback_source_type="api",
            source_info=source,
            **kwargs,
        )
        ids.append(str(feedback_id))

    add(
        "human_verdict",
        score=answer["verdict"],
        value="Pass" if answer["verdict"] else "Fail",
    )
    if "failure_type" in answer:
        add(
            "human_failure_type",
            score=answer["failure_type"],
            value=LABEL[answer["failure_type"]],
        )
    if "note" in answer:
        add("human_note", value=answer["note"])
    return ids


def post_to_braintrust(plan: list, project: str) -> None:
    """Log the first simulated reviewer's answers as Braintrust human-review
    scores. Braintrust keeps one value per score on a row, so a second reviewer
    would overwrite the first. Matches sim-reviewer-a on LangSmith exactly.

    Braintrust has no undo for this: the scores merge into each row."""
    import braintrust

    api_key = os.environ.get("BRAINTRUST_API_KEY")
    if not api_key:
        sys.exit(
            "BRAINTRUST_API_KEY is not set. Pass --env-file with a file that has it."
        )
    logger = braintrust.init_logger(project=project, api_key=api_key, set_current=False)
    sent = 0
    for row, reviewer, answer in plan:
        if reviewer != "sim-reviewer-a":
            continue
        scores = {"human_verdict": float(answer["verdict"])}
        if "failure_type" in answer:
            scores["human_failure_type"] = (answer["failure_type"] - 1) / (
                len(FAILURE_MODES) - 1
            )
        logger.log_feedback(
            id=row["run_id"],
            scores=scores,
            comment=answer.get("note"),
            metadata={"synthetic": True, "reviewer": reviewer},
            source="external",
        )
        sent += 1
    logger.flush()
    print(f"Logged {sent} simulated reviews to Braintrust project '{project}'.")


def undo(client: Client, path: Path) -> None:
    ids = json.loads(path.read_text())["feedback_ids"]
    for feedback_id in ids:
        client.delete_feedback(feedback_id)
    print(f"Deleted {len(ids)} synthetic feedback entries from {path.name}.")


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--manifest", type=Path, help="answer key to review (default: newest in out/)"
    )
    ap.add_argument(
        "--reviewers",
        type=int,
        default=2,
        help="simulated reviewers per trace (default 2)",
    )
    ap.add_argument(
        "--seed", type=int, default=21, help="random seed for repeatable answers"
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="show agreement with the key, send nothing",
    )
    ap.add_argument(
        "--braintrust",
        action="store_true",
        help="write the first reviewer's answers to Braintrust instead of LangSmith",
    )
    ap.add_argument(
        "--braintrust-project",
        default=os.environ.get("BRAINTRUST_PROJECT", "My Project"),
        help="Braintrust project (default My Project)",
    )
    ap.add_argument(
        "--undo", type=Path, help="delete the feedback listed in this receipt file"
    )
    ap.add_argument(
        "--project",
        default=None,
        help="project name, if the traces are not under an agent",
    )
    args = ap.parse_args()

    if not (args.dry_run or args.braintrust) and not os.environ.get(
        "LANGSMITH_API_KEY"
    ):
        sys.exit("LANGSMITH_API_KEY is not set. Run with --env-file .env.")

    if args.undo:
        undo(Client(), args.undo)
        return

    manifest = args.manifest or latest_manifest()
    rows = load_manifest(manifest)
    rng = random.Random(args.seed)

    plan = [
        (row, f"sim-reviewer-{chr(97 + r)}", review(row, rng))
        for row in rows
        for r in range(args.reviewers)
    ]

    agree = Counter()
    for row, _, answer in plan:
        agree[row["expected"] == ("pass" if answer["verdict"] else "fail")] += 1
    total = sum(agree.values())
    print(
        f"{len(plan)} simulated reviews of {len(rows)} traces from {manifest.name}. "
        f"Verdict agreement with the answer key: {agree[True] / total:.0%}."
    )

    if args.dry_run:
        return

    if args.braintrust:
        post_to_braintrust(plan, args.braintrust_project)
        return

    try:
        project, address = resolve_destination(project_name=args.project)
    except (EnvAddressError, LangSmithUserError) as exc:
        sys.exit(f"Cannot resolve where the traces live: {exc}")
    client = Client()
    project_id = asyncio.run(resolve_project_id(client, project, address))
    feedback_ids: list[str] = []
    OUT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    receipt = OUT_DIR / f"synthetic-feedback-{stamp}.json"
    try:
        for row, reviewer, answer in plan:
            feedback_ids += post(client, project_id, row, reviewer, answer)
        client.flush()
    finally:
        # Written even if a call fails partway, so --undo can still clean up.
        receipt.write_text(
            json.dumps({"manifest": manifest.name, "feedback_ids": feedback_ids})
        )
    print(f"Wrote {len(feedback_ids)} feedback entries. Receipt for --undo: {receipt}")


if __name__ == "__main__":
    main()
