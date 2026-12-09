"""Send the same synthetic traces to Braintrust that send_traces.py sent to LangSmith.

Reads an answer key from send_traces.py, rebuilds the identical traces from its
seed, and logs them to a Braintrust project. Each trace's root row ID is the
LangSmith run ID, so one answer key joins results from both platforms.

It also creates the human-review scores (the Braintrust counterpart of the
LangSmith rubric) and flags every trace for review. The answer key is never sent.

Usage:
    uv run --env-file .env python send_to_braintrust.py
    uv run --env-file .env python send_to_braintrust.py --manifest out/manifest-<batch>.jsonl
    uv run python send_to_braintrust.py --dry-run
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

import truststore

# See send_traces.py: use the OS keychain so corporate-proxy certificates work.
truststore.inject_into_ssl()

import braintrust
import requests

from fill_queue import FAILURE_MODES, latest_manifest, load_manifest
from send_traces import AGENT_NAME, rebuild_plans

API_URL = "https://api.braintrust.dev"
DEFAULT_PROJECT = "My Project"
REVIEW_FLAG = {"__bt_default_review_list": {"status": "PENDING"}}


def failure_type_value(index: int) -> float:
    """Braintrust category values must sit between 0 and 1, so the seven
    failure types are spread evenly across that range."""
    return (index - 1) / (len(FAILURE_MODES) - 1)


def review_scores() -> list[dict]:
    """The Braintrust equivalent of the LangSmith rubric. Free-text notes go in
    the comment on each review, so there is no score for them."""
    return [
        {
            "name": "human_verdict",
            "description": "Did the agent do the right thing for this user?",
            "score_type": "categorical",
            "categories": [{"name": "Pass", "value": 1}, {"name": "Fail", "value": 0}],
        },
        {
            "name": "human_failure_type",
            "description": "If it failed, what went wrong?",
            "score_type": "categorical",
            "categories": [
                {"name": label, "value": failure_type_value(v)}
                for v, label in FAILURE_MODES
            ],
        },
    ]


def ensure_review_scores(project_id: str, api_key: str) -> None:
    """Create the review scores. An existing score with the same name is
    returned unchanged, so this is safe to repeat."""
    for score in review_scores():
        response = requests.post(
            f"{API_URL}/v1/project_score",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                **score,
                "project_id": project_id,
                "config": {"destination": "score", "object_types": ["project_logs"]},
            },
            timeout=30,
        )
        if not response.ok:
            sys.exit(
                f"Could not create score '{score['name']}': {response.status_code} {response.text[:300]}"
            )


def fetch_root_ids(project_id: str, api_key: str) -> set[str]:
    """IDs of the root spans now in the project, read back from Braintrust."""
    response = requests.post(
        f"{API_URL}/btql",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "query": f"select: id | from: project_logs('{project_id}') spans | filter: is_root | limit: 1000"
        },
        timeout=60,
    )
    response.raise_for_status()
    return {row["id"] for row in response.json().get("data", [])}


def epoch(moment: datetime) -> float:
    return moment.timestamp()


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--manifest", type=Path, help="answer key to mirror (default: newest in out/)"
    )
    ap.add_argument(
        "--project",
        default=os.environ.get("BRAINTRUST_PROJECT", DEFAULT_PROJECT),
        help=f"Braintrust project (default {DEFAULT_PROJECT})",
    )
    ap.add_argument(
        "--seed",
        type=int,
        help="seed of the batch, if the answer key does not record it",
    )
    ap.add_argument(
        "--no-review",
        action="store_true",
        help="skip the review scores and the review flag",
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="check the rebuild against the answer key, send nothing",
    )
    args = ap.parse_args()

    manifest = args.manifest or latest_manifest()
    rows = load_manifest(manifest)
    seed = args.seed if args.seed is not None else rows[0].get("seed", 7)
    plans = rebuild_plans(rows, manifest.name, args.seed)
    print(
        f"Answer key: {manifest.name}. Rebuilt {len(plans)} identical traces (seed {seed})."
    )

    if args.dry_run:
        print(f"Dry run. Would log them to Braintrust project '{args.project}'.")
        return

    api_key = os.environ.get("BRAINTRUST_API_KEY")
    if not api_key:
        sys.exit(
            "BRAINTRUST_API_KEY is not set. Add it to .env, or pass another --env-file."
        )

    logger = braintrust.init_logger(
        project=args.project, api_key=api_key, set_current=False
    )
    project_id = str(logger.id)
    if not args.no_review:
        ensure_review_scores(project_id, api_key)

    batch_id = rows[0]["batch_id"]
    for row, plan in zip(rows, plans, strict=True):
        run_id = row["run_id"]
        metadata = {"synthetic": True, "batch_id": batch_id, "case_ref": run_id[:8]}
        if not args.no_review:
            metadata["~__bt_review_lists"] = REVIEW_FLAG
        root = logger.start_span(
            name=AGENT_NAME,
            type="task",
            start_time=epoch(plan.start),
            span_id=run_id,
            root_span_id=run_id,
            id=run_id,
            set_current=False,
            input=plan.root_inputs,
            metadata=metadata,
            tags=["synthetic", batch_id],
        )
        for step in plan.steps:
            child = root.start_span(
                name=step.name,
                type=step.run_type,
                start_time=epoch(step.start),
                set_current=False,
                input=step.inputs,
                output=step.outputs,
                **({"error": step.error} if step.error else {}),
            )
            child.end(end_time=epoch(step.end))
        root.log(output=plan.root_outputs)
        root.end(end_time=epoch(plan.end))
    logger.flush()

    landed = fetch_root_ids(project_id, api_key) & {r["run_id"] for r in rows}
    print(
        f"Logged {len(rows)} traces to Braintrust project '{args.project}'. "
        f"Read back {len(landed)} of {len(rows)} root rows."
    )
    if len(landed) < len(rows):
        sys.exit(
            "Some traces were not found yet. Braintrust can take a few seconds. Run the check again shortly."
        )


if __name__ == "__main__":
    main()
