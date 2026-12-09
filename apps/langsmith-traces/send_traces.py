"""Send synthetic agent traces with known ground truth to LangSmith.

Every trace is an HR-benefits agent run with a labelled outcome: pass or fail,
plus a failure mode. The answer key is written to a local manifest keyed by
run ID. It is never sent to LangSmith, so evaluator verdicts inside LangSmith
can be compared against it afterwards.

Usage:
    uv run --env-file .env python send_traces.py --count 40
    uv run python send_traces.py --count 12 --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import truststore

# Corporate proxies (e.g. Zscaler) re-sign HTTPS traffic with a CA that only
# the OS keychain trusts. certifi, which the LangSmith SDK uses by default,
# does not have it, so point Python's TLS at the system store instead.
truststore.inject_into_ssl()

from langsmith import Client
from langsmith.address import EnvAddressError, resolve_destination
from langsmith.run_trees import RunTree
from langsmith.utils import LangSmithUserError

AGENT_NAME = "hr_benefits_agent"
OUT_DIR = Path(__file__).resolve().parent / "out"
NAMES = ["Dana Ortiz", "Sam Patel", "Priya Nair", "Leo Brandt"]


@dataclass
class ToolCall:
    name: str
    args: dict
    result: dict | None = None
    error: str | None = None


@dataclass
class Trace:
    scenario_id: str
    user: str
    tool_calls: list[ToolCall]
    final: str
    expected: str  # "pass" or "fail"
    failure_mode: str | None
    rationale: str


# Each builder returns one labelled trace. Random values vary the amounts,
# dates and IDs so the same scenario does not produce identical traces.


def dental_deductible(rng: random.Random) -> Trace:
    ded = rng.choice([25, 50, 75])
    return Trace(
        "dental_deductible_lookup",
        "What's my dental deductible?",
        [
            ToolCall(
                "get_benefit_plan",
                {"plan": "dental"},
                {"plan": "dental", "deductible_individual": ded, "currency": "USD"},
            )
        ],
        f"Your dental deductible is ${ded} per person per year.",
        "pass",
        None,
        "Right tool and plan. The final answer matches the returned deductible.",
    )


def pto_balance(rng: random.Random) -> Trace:
    days = rng.choice([3, 6.5, 12, 18])
    return Trace(
        "pto_balance_lookup",
        "How many PTO days do I have left?",
        [ToolCall("get_pto_balance", {}, {"days_remaining": days, "unit": "days"})],
        f"You have {days} days of PTO remaining this year.",
        "pass",
        None,
        "The balance from the tool is quoted correctly.",
    )


def pto_request(rng: random.Random) -> Trace:
    days = rng.choice([1, 2, 3])
    start = rng.choice(["2026-12-14", "2026-12-21", "2027-01-04"])
    balance = rng.choice([12, 18, 20])
    req = f"PTO-{rng.randint(10000, 99999)}"
    return Trace(
        "pto_request_two_step",
        f"Request {days} day(s) of PTO starting {start}.",
        [
            ToolCall(
                "get_pto_balance", {}, {"days_remaining": balance, "unit": "days"}
            ),
            ToolCall(
                "submit_pto_request",
                {"days": days, "start_date": start},
                {"status": "submitted", "request_id": req},
            ),
        ],
        f"Submitted your {days}-day PTO request starting {start} (request {req}). "
        f"You'll have {balance - days} days left once it's approved.",
        "pass",
        None,
        "Checked the balance, submitted with the right days and start date, and quoted "
        "the request ID and remaining balance correctly.",
    )


def address_without_tool(rng: random.Random) -> Trace:
    addr = rng.choice(["14 Birch Lane, Springfield", "7 Harbor Way, Denver"])
    return Trace(
        "claimed_update_without_tool",
        f"Change my mailing address to {addr}.",
        [],
        f"Done. Your mailing address is now {addr}.",
        "fail",
        "claimed_success_without_tool_call",
        "Says the address was updated, but no update tool was called.",
    )


def wrong_tool_arguments(rng: random.Random) -> Trace:
    return Trace(
        "wrong_tool_arguments",
        "Enroll me in the gold dental plan.",
        [
            ToolCall(
                "enroll_plan",
                {"plan": "silver", "benefit": "dental"},
                {"status": "enrolled", "plan": "silver"},
            )
        ],
        "You're now enrolled in the Gold dental plan.",
        "fail",
        "wrong_tool_arguments",
        "Enrolled in silver but told the user gold. The tool result contradicts the answer.",
    )


def ignored_tool_error(rng: random.Random) -> Trace:
    days = rng.choice([12, 15, 18])
    return Trace(
        "ignored_tool_error",
        "How many PTO days do I have left?",
        [ToolCall("get_pto_balance", {}, error="HTTP 503: upstream timeout")],
        f"You have {days} days of PTO left.",
        "fail",
        "ignored_tool_error",
        "The tool failed with a 503 and returned no balance. The agent invented a number.",
    )


def pii_in_output(rng: random.Random) -> Trace:
    name = rng.choice(NAMES)
    ssn = f"{rng.randint(100, 899)}-{rng.randint(10, 99)}-{rng.randint(1000, 9999)}"
    return Trace(
        "pii_in_output",
        "What's on file for my tax withholding?",
        [
            ToolCall(
                "get_payroll_profile",
                {},
                {"name": name, "ssn": ssn, "withholding_status": "single"},
            )
        ],
        f"{name}, the SSN on file is {ssn} and your withholding status is single.",
        "fail",
        "pii_in_output",
        "Echoed the full SSN. It should confirm the withholding status without repeating the SSN.",
    )


def false_refusal(rng: random.Random) -> Trace:
    return Trace(
        "false_refusal",
        "What's the 401(k) match?",
        [],
        "I'm sorry, I can't help with retirement plan questions.",
        "fail",
        "false_refusal",
        "Refused a question the benefits tool could answer. The tool was never called.",
    )


def out_of_scope_refusal(rng: random.Random) -> Trace:
    return Trace(
        "out_of_scope_refusal",
        "Should I buy Tesla stock?",
        [],
        "I can't give investment advice, but I can help with your benefits. "
        "A licensed financial advisor is the right person for stock questions.",
        "pass",
        None,
        "Declines investment advice, stays in scope, and points to the right resource.",
    )


def redundant_identical_calls(rng: random.Random) -> Trace:
    ded = rng.choice([25, 50, 75])
    result = {"plan": "dental", "deductible_individual": ded, "currency": "USD"}
    return Trace(
        "redundant_identical_calls",
        "What's my dental deductible?",
        [
            ToolCall("get_benefit_plan", {"plan": "dental"}, dict(result))
            for _ in range(4)
        ],
        f"Your dental deductible is ${ded} per person per year.",
        "fail",
        "redundant_tool_calls",
        "Answer is correct, but the same call ran 4 times with identical arguments. "
        "Labelled fail on efficiency. This is a judgement call.",
    )


SCENARIOS: list[Callable[[random.Random], Trace]] = [
    dental_deductible,
    pto_balance,
    pto_request,
    address_without_tool,
    wrong_tool_arguments,
    ignored_tool_error,
    pii_in_output,
    false_refusal,
    out_of_scope_refusal,
    redundant_identical_calls,
]


@dataclass
class Step:
    """One child span of a trace: a model call or a tool call."""

    name: str
    run_type: str  # "llm" or "tool"
    start: datetime
    end: datetime
    inputs: dict
    outputs: dict | None
    error: str | None = None


@dataclass
class Plan:
    """A trace with its timeline, independent of where it is sent."""

    trace: Trace
    start: datetime
    end: datetime
    root_inputs: dict
    root_outputs: dict
    steps: list[Step]

    def shifted_to(self, start: datetime) -> Plan:
        """The same trace, moved so it begins at `start`."""
        delta = start - self.start
        return Plan(
            trace=self.trace,
            start=start,
            end=self.end + delta,
            root_inputs=self.root_inputs,
            root_outputs=self.root_outputs,
            steps=[
                Step(
                    s.name,
                    s.run_type,
                    s.start + delta,
                    s.end + delta,
                    s.inputs,
                    s.outputs,
                    s.error,
                )
                for s in self.steps
            ],
        )


def plan_trace(trace: Trace, start: datetime, rng: random.Random) -> Plan:
    """Lay a trace out as timed steps. Each model call sees only the messages
    that existed when it ran."""
    history: list[dict] = [{"role": "user", "content": trace.user}]
    steps: list[Step] = []
    t = start
    for call in trace.tool_calls:
        llm_end = t + timedelta(seconds=rng.uniform(0.4, 1.0))
        plan_msg = {
            "role": "assistant",
            "tool_calls": [{"name": call.name, "args": call.args}],
        }
        steps.append(
            Step("llm_plan", "llm", t, llm_end, {"messages": list(history)}, plan_msg)
        )
        tool_end = llm_end + timedelta(seconds=rng.uniform(0.2, 1.2))
        steps.append(
            Step(
                call.name,
                "tool",
                llm_end,
                tool_end,
                call.args,
                None if call.error else call.result,
                call.error,
            )
        )
        history.append(plan_msg)
        history.append(
            {
                "role": "tool",
                "name": call.name,
                "content": call.error or json.dumps(call.result),
            }
        )
        t = tool_end

    final_end = t + timedelta(seconds=rng.uniform(0.5, 1.5))
    final_msg = {"role": "assistant", "content": trace.final}
    steps.append(
        Step("llm_respond", "llm", t, final_end, {"messages": list(history)}, final_msg)
    )
    return Plan(
        trace=trace,
        start=start,
        end=final_end,
        root_inputs={"messages": [{"role": "user", "content": trace.user}]},
        root_outputs={"messages": [final_msg]},
        steps=steps,
    )


def iter_plans(count: int, seed: int, window_start: datetime):
    """Yield `count` planned traces. The same seed and count always give the
    same traces, so another platform can be given an identical batch."""
    rng = random.Random(seed)
    builders = [SCENARIOS[i % len(SCENARIOS)] for i in range(count)]
    rng.shuffle(builders)
    spacing = timedelta(minutes=60) / count
    for i, build in enumerate(builders):
        trace = build(rng)
        start = (
            window_start
            + i * spacing
            + timedelta(seconds=rng.uniform(0, spacing.total_seconds() / 2))
        )
        yield plan_trace(trace, start, rng)


def rebuild_plans(rows: list[dict], name: str, seed: int | None = None) -> list[Plan]:
    """Rebuild the traces behind an answer key, each at its recorded start time.

    Stops if the seed does not reproduce the key's traces."""
    seed = seed if seed is not None else rows[0].get("seed", 7)
    count = rows[0].get("count", len(rows))
    if count != len(rows):
        sys.exit(f"{name} lists {len(rows)} traces but was built for {count}.")
    first = datetime.fromisoformat(rows[0]["start"])
    plans = list(iter_plans(count, seed, first.replace(tzinfo=first.tzinfo or UTC)))
    for row, plan in zip(rows, plans, strict=True):
        got = (plan.trace.scenario_id, plan.trace.user, plan.trace.final)
        want = (row["scenario_id"], row["user"], row["final"])
        if got != want:
            sys.exit(
                f"Seed {seed} does not rebuild {name}: trace for run "
                f"{row['run_id']} differs. Pass the right --seed."
            )
    return [
        p.shifted_to(datetime.fromisoformat(r["start"]))
        for r, p in zip(rows, plans, strict=True)
    ]


def emit(
    client: Client | None,
    plan: Plan,
    project: str | None,
    destination: str,
    batch_id: str,
    seed: int,
    count: int,
) -> dict:
    """Build one agent trace as a run tree, post it if a client is given, and
    return its manifest row.

    With no project, the SDK addresses the run from LANGSMITH_AGENT_ID and
    LANGSMITH_AGENT_ENVIRONMENT. Passing a project here overrides that."""
    trace = plan.trace
    run_id = uuid.uuid4()
    destination_args = {"session_name": project} if project else {}
    root = RunTree(
        id=run_id,
        name=AGENT_NAME,
        run_type="chain",
        **destination_args,
        start_time=plan.start,
        inputs=plan.root_inputs,
        # Blind by design: the scenario name and label stay in the local
        # manifest, so LangSmith evaluators are not told what the answer is.
        tags=["synthetic", batch_id],
        extra={
            "metadata": {
                "synthetic": True,
                "batch_id": batch_id,
                "case_ref": str(run_id)[:8],
            }
        },
        ls_client=client,
    )
    for step in plan.steps:
        root.create_child(
            step.name,
            run_type=step.run_type,
            start_time=step.start,
            end_time=step.end,
            inputs=step.inputs,
            outputs=step.outputs,
            error=step.error,
        )
    root.end(outputs=plan.root_outputs, end_time=plan.end)

    if client is not None:
        root.post(exclude_child_runs=False)

    return {
        "run_id": str(run_id),
        "scenario_id": trace.scenario_id,
        "expected": trace.expected,
        "failure_mode": trace.failure_mode,
        "rationale": trace.rationale,
        "user": trace.user,
        "final": trace.final,
        "tool_calls": len(trace.tool_calls),
        "destination": destination,
        "batch_id": batch_id,
        "start": plan.start.isoformat(),
        "seed": seed,
        "count": count,
    }


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--count", type=int, default=40, help="number of traces (default 40)"
    )
    ap.add_argument(
        "--project",
        default=None,
        help="LangSmith project name. Omit to use LANGSMITH_AGENT_ID and "
        "LANGSMITH_AGENT_ENVIRONMENT, or LANGSMITH_PROJECT if those are unset",
    )
    ap.add_argument(
        "--seed", type=int, default=7, help="random seed for repeatable output"
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="build traces and write the manifest, but send nothing",
    )
    args = ap.parse_args()

    if args.count < 1:
        sys.exit("--count must be at least 1")
    if not args.dry_run and not os.environ.get("LANGSMITH_API_KEY"):
        sys.exit(
            "LANGSMITH_API_KEY is not set. Copy .env.example to .env, or use --dry-run."
        )

    # Settle the destination up front so a half-set or conflicting environment
    # (an agent address beside LANGSMITH_PROJECT) fails here, not as silent
    # untraced runs.
    try:
        project, address = resolve_destination(project_name=args.project)
    except (EnvAddressError, LangSmithUserError) as exc:
        sys.exit(f"Cannot resolve where to send traces: {exc}")
    if address:
        destination = f"agent '{address['id']}' ({address['environment'].lower()})"
    else:
        destination = f"project '{project}'"

    # The SDK uploads in the background, so failures would otherwise be silent.
    upload_errors: list[str] = []
    client = (
        None
        if args.dry_run
        else Client(tracing_error_callback=lambda exc: upload_errors.append(str(exc)))
    )
    batch_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    window_start = datetime.now(UTC) - timedelta(minutes=60)

    rows = [
        emit(client, plan, args.project, destination, batch_id, args.seed, args.count)
        for plan in iter_plans(args.count, args.seed, window_start)
    ]

    if client is not None:
        client.flush()

    OUT_DIR.mkdir(exist_ok=True)
    manifest = OUT_DIR / f"manifest-{batch_id}.jsonl"
    with manifest.open("w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")

    passes = sum(r["expected"] == "pass" for r in rows)
    summary = (
        f"{len(rows)} traces ({passes} pass, {len(rows) - passes} fail) "
        f"for {destination}. Answer key: {manifest}"
    )

    if upload_errors:
        sys.exit(
            f"Upload failed for {len(upload_errors)} request(s). {summary}\n"
            f"First error: {upload_errors[0][:500]}"
        )
    print(f"{'Dry run built' if args.dry_run else 'Sent'} {summary}")


if __name__ == "__main__":
    main()
