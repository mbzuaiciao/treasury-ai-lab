"""EXP-004: one frozen output-budget follow-up; mock-only until separately approved."""
import argparse
import copy
from decimal import Decimal as D
import json
from pathlib import Path
import re
import sys
import time

from treasury_ai import exp003_meta_runner as base

ROOT = base.ROOT
DIRECTORY = ROOT / "experiments/004-output-budget"
REFERENCE = ROOT / "experiments/003-policy-interpretation/runs/exp003-meta-issue14-20261207-01"
OUTPUT_TOKENS = 4096
PROPOSED_BUDGET = D("0.60")


def prepare():
    fixtures, candidates, old_plan = base.prepare()
    plan = copy.deepcopy(old_plan)
    for item in plan:
        item["request"]["max_output_tokens"] = OUTPUT_TOKENS
        item["request_sha256"] = base.digest(base.encoded(item["request"]))
    return fixtures, candidates, plan


def verify_reference():
    base.checked_manifest()
    inventory = base.experiment.v1.load_json(REFERENCE / "integrity.json")
    for name, expected in inventory["files"].items():
        if base.digest((ROOT / name).read_bytes()) != expected:
            raise ValueError("EXP-003 reference archive changed")


def proposed_manifest():
    verify_reference()
    _, _, plan = prepare()
    size = sum(len(base.encoded(item["request"])) for item in plan)
    approx_input, bound_input = (size + 3) // 4 + 24 * 64, size + 24 * 64
    output_cap = 24 * OUTPUT_TOKENS
    def price(tokens):
        return str((D(tokens) * D("1.25") + D(output_cap) * D("4.25")) / 1000000)
    prior = base.checked_manifest()
    return {"experiment": "EXP-004", "protocol_version": 1, "source_scoring_protocol": "EXP-003 v2 unchanged",
        "status": "prepared_no_inference_authorization", "issue": 16,
        "endpoint": base.ENDPOINT, "provider": "Meta Model API", "model_identifier": base.MODEL,
        "settings": {**copy.deepcopy(base.SETTINGS), "max_output_tokens": OUTPUT_TOKENS},
        "sole_request_change": {"field": "max_output_tokens", "from": 2048, "to": OUTPUT_TOKENS},
        "snapshot_limitation": prior["snapshot_limitation"],
        "unsupported_or_omitted_settings": prior["unsupported_or_omitted_settings"],
        "ordering": prior["ordering"], "runner_limits": prior["runner_limits"],
        "source_manifest": {"path": str((base.DIRECTORY / "proposed-manifest.json").relative_to(ROOT)),
                            "sha256": base.digest((base.DIRECTORY / "proposed-manifest.json").read_bytes())},
        "source_archive": {"path": str(REFERENCE.relative_to(ROOT)),
                           "integrity_sha256": base.digest((REFERENCE / "integrity.json").read_bytes()),
                           "truncations": 5, "planned_requests": 24},
        "frozen_packet_package_sha256": prior["package_sha256"], "prompt_sha256": prior["prompt_sha256"],
        "source_runner_sha256": base.digest(Path(base.__file__).read_bytes()),
        "runner_sha256": base.digest(Path(__file__).read_bytes()),
        "protocol_sha256": base.digest((DIRECTORY / "protocol.md").read_bytes()),
        "primary_endpoint": "max_output_tokens truncations out of 24 versus 5/24; improvement iff <5; zero separately",
        "strict_representation_criterion": "unchanged exp003_v2.comparison, reported independently",
        "resource_estimate": {"total_request_bytes": size, "approximate_input_tokens": approx_input,
            "byte_based_input_planning_bound": bound_input, "maximum_output_tokens_including_reasoning": output_cap,
            "usd_per_million_input": "1.25", "usd_per_million_cached_input": "0.15", "usd_per_million_output": "4.25",
            "approximate_usd_at_output_cap": price(approx_input), "conservative_usd_at_output_cap": price(bound_input),
            "proposed_budget_usd": str(PROPOSED_BUDGET), "method": "same byte-based planning heuristics as EXP-003; no measured EXP-004 usage",
            "rate_source": "https://dev.meta.ai/docs/pricing-rate-limits", "local_gpu_required": False},
        "plan": [{key: item[key] for key in ("index", "fixture_id", "arm", "request_sha256")} for item in plan],
        "approval_required": "separate EXP-004 exact-manifest/model/paid/single-run approval and budget >=0.60; prior approvals consumed"}


def checked_manifest():
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    manifest = base.experiment.v1.load_json(DIRECTORY / "proposed-manifest.json")
    if manifest != proposed_manifest():
        raise ValueError("EXP-004 manifest, source, protocol or plan changed; review required")
    freeze = base.experiment.v1.load_json(DIRECTORY / "freeze.json")
    for name, expected in freeze["sha256"].items():
        if base.digest((ROOT / name).read_bytes()) != expected:
            raise ValueError("EXP-004 frozen content changed")
    return manifest


def old_case_records():
    return {(row["arm"], row["fixture_id"]): row for row in
            base.experiment.v1.load_json(REFERENCE / "analysis.json")["case_records"]}


def compare_followup(records, scores, *, mock_only):
    """Descriptive pre-specified budget endpoint; strict scorer is unchanged."""
    old = old_case_records()
    rows = {(arm, row["id"]): row for arm, score in scores.items() for row in score["rows"]}
    old_scores = base.experiment.v1.load_json(REFERENCE / "summary.json")["scores"]
    old_rows = {(arm, row["id"]): row for arm, score in old_scores.items() for row in score["rows"]}
    new = {(row["arm"], row["fixture_id"]): row for row in records}
    if len(new) != len(records) or not set(new) <= set(old):
        raise ValueError("duplicate or unknown case/arm pair")
    def truncated(row):
        return (row.get("status") == "incomplete"
                and (row.get("incomplete_details") or {}).get("reason") == "max_output_tokens")
    count = sum(truncated(row) for row in records)
    comparable = (not mock_only and len(new) == 24 and all(
        row.get("http_status") == 200 and row.get("status") in ("completed", "incomplete")
        and row.get("model") == base.MODEL for row in records))
    outcome = ("reduced" if count < 5 else "unchanged" if count == 5 else "increased") if comparable else "not_evaluable"
    pairs = [{"arm": arm, "fixture_id": fixture_id,
              "old": {"observation": prior, "score": old_rows[(arm, fixture_id)]},
              "new": {"observation": new.get((arm, fixture_id)), "score": rows[(arm, fixture_id)]}}
             for (arm, fixture_id), prior in old.items()]
    return {"primary": {"reference_truncations": 5, "planned_requests": 24,
                        "observed_truncations": count, "observed_responses": len(new),
                        "evaluable": comparable, "outcome": outcome,
                        "change_vs_reference": count - 5 if comparable else None,
                        "zero_truncations": count == 0 if comparable else None},
            "original_strict_pilot_outcome": base.experiment.comparison(scores["unaided"], scores["grounded"]),
            "paired_transitions": pairs, "interpretation_limit": "one temporal repeat; no significance or causal isolation"}


def run(output, transport, *, mock_only, approval=None, clock=base.archived.utc_now,
        timer=time.monotonic, pause=time.sleep):
    """Run-specific coordination reusing the unchanged Meta transport/parser/scorer."""
    manifest = checked_manifest()
    fixtures, candidates, plan = prepare()
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    base.write_json(output / "manifest.json", manifest)
    base.write_json(output / "runtime.json", {"experiment": "EXP-004", "started_utc": clock(),
        "mock_only": mock_only, "python": sys.version,
        "manifest_sha256": base.digest((DIRECTORY / "proposed-manifest.json").read_bytes())})
    if approval is not None:
        base.write_json(output / "approval.json", approval)
    responses = {arm: {} for arm in ("unaided", "grounded")}
    observations, attempts, aborted = [], 0, False
    for item in plan:
        case = output / f"{item['index']:02d}-{item['arm']}-{item['fixture_id']}"
        case.mkdir()
        with (case / "request.json").open("xb") as stream:
            stream.write(base.encoded(item["request"]))
        for attempt in (1, 2):
            attempts += 1
            start, tick = clock(), timer()
            base.write_json(case / f"attempt-{attempt}-started.json", {"started_utc": start,
                "request_sha256": item["request_sha256"], "attempt": attempt})
            reply, parsed, usage, raw, error, retry = None, None, None, {}, None, False
            try:
                if len(base.encoded(item["request"])) > manifest["runner_limits"]["max_request_utf8_bytes"]:
                    raise ValueError("request exceeds reviewed bound")
                reply = transport(copy.deepcopy(item["request"]))
                (case / f"response-{attempt}.txt").write_text(reply["body"])
                raw = json.loads(reply["body"], object_pairs_hook=base.archived.unique_object)
                parsed, usage, error, aborted = base.parse_reply(reply)
            except base.archived.NoCompletionTransportError:
                error, retry = "verified pre-connect failure", attempt == 1
                aborted = not retry
            except Exception:
                error, aborted = "request failed; no safe retry", True
            elapsed = timer() - tick
            cost = "0" if mock_only else base.usage_cost(usage)
            record = {"attempt": attempt, "started_utc": start, "ended_utc": clock(),
                "latency_seconds": elapsed, "mock_only": mock_only, "retry": retry, "error": error,
                "http_status": reply.get("http_status") if reply else None,
                "request_id": reply.get("request_id") if reply else None, "usage": usage,
                "estimated_cost_usd": cost, "cost_kind": "mock_zero" if mock_only else "uncached_estimate_not_invoice"}
            base.write_json(case / f"attempt-{attempt}.json", record)
            if retry:
                pause(1)
                continue
            responses[item["arm"]][item["fixture_id"]] = parsed
            base.write_json(case / "parsed.json", parsed)
            observations.append({"index": item["index"], "arm": item["arm"], "fixture_id": item["fixture_id"],
                "http_status": record["http_status"], "status": raw.get("status"), "model": raw.get("model"),
                "incomplete_details": raw.get("incomplete_details"), "usage": usage, "parse_error": error,
                "latency_seconds": elapsed, "uncached_rate_estimate_usd": cost})
            break
        if aborted:
            break
    for arm, parsed in responses.items():
        base.write_json(output / f"{arm}-responses.json", parsed)
    scores = {arm: base.experiment.score(parsed, fixtures, candidates) for arm, parsed in responses.items()}
    result = {"experiment": "EXP-004", "mode": "mock_only_not_scientific_result" if mock_only else "approved_single_EXP004",
        "status": "aborted_preserve_failures" if aborted else "finished_stop_for_review", "ended_utc": clock(),
        "attempts": attempts, "observations": observations, "scores": scores,
        "followup_comparison": compare_followup(observations, scores, mock_only=mock_only)}
    base.write_json(output / "summary.json", result)
    return result


def check_approval(path):
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    approval = base.experiment.v1.load_json(path)
    valid = (isinstance(approval, dict) and approval.get("experiment") == "EXP-004"
             and approval.get("provider") == "Meta Model API" and approval.get("model_identifier") == base.MODEL
             and approval.get("manifest_sha256") == base.digest((DIRECTORY / "proposed-manifest.json").read_bytes())
             and all(approval.get(key) is True for key in ("model_configuration_approved", "paid_endpoint_approved",
                     "execution_approved", "snapshot_limitation_accepted"))
             and isinstance(approval.get("run_id"), str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", approval["run_id"])
             and re.fullmatch(r"https://github\.com/mbzuaiciao/treasury-ai-lab/(?:issues|pull)/\d+(?:#[A-Za-z0-9_-]+)?",
                              str(approval.get("investigator_reference", ""))))
    try:
        budget_ok = (valid and isinstance(approval.get("budget_usd"), str)
                     and D(approval["budget_usd"]).is_finite() and D(approval["budget_usd"]) >= PROPOSED_BUDGET)
    except Exception:
        budget_ok = False
    if not budget_ok:
        raise ValueError("new exact EXP-004 approval and budget >=0.60 required; prior approvals are consumed")
    allowed = ("experiment", "provider", "model_identifier", "manifest_sha256", "model_configuration_approved",
               "paid_endpoint_approved", "execution_approved", "snapshot_limitation_accepted", "run_id",
               "investigator_reference", "budget_usd")
    return {key: approval[key] for key in allowed}


def main():
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approval", type=Path)
    args = parser.parse_args()
    try:
        checked_manifest()
        if args.execute:
            if args.approval is None:
                raise ValueError("separate EXP-004 approval required")
            approval = check_approval(args.approval)
            if args.output.exists():
                raise ValueError("fresh output directory required")
            base.write_json(args.approval.with_name(args.approval.name + ".used"),
                            {"experiment": "EXP-004", "run_id": approval["run_id"], "claimed_utc": base.archived.utc_now()})
            transport = base.MetaTransport(approval)
        else:
            approval, transport = None, base.MockTransport()
        result = run(args.output, transport, mock_only=args.dry_run, approval=approval)
        print(json.dumps({"mode": result["mode"], "attempts": result["attempts"], "status": result["status"],
                          "primary": result["followup_comparison"]["primary"],
                          "strict": result["followup_comparison"]["original_strict_pilot_outcome"]}))
    except Exception:
        parser.exit(1, "EXP-004 stopped; check reviewed local configuration and approval. No secret values displayed.\n")


if __name__ == "__main__":
    main()
