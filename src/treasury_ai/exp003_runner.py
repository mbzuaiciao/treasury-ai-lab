"""Single-provider EXP-003 pilot runner. Default operation is mock-only."""
import argparse
import copy
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import platform
import socket
import sys
import time
import urllib.error
import urllib.request

from treasury_ai import exp003_v2 as experiment
from treasury_ai.exp003 import load_json, unique_object

DIRECTORY = experiment.v1.DIRECTORY / "run-preparation"
MODEL = "gpt-5.4-mini-2026-03-17"
ENDPOINT = "https://api.openai.com/v1/responses"
SETTINGS = {"model": MODEL, "reasoning": {"effort": "none"}, "temperature": 0,
            "top_p": 1, "max_output_tokens": 2048, "tools": [], "tool_choice": "none",
            "text": {"format": {"type": "text"}, "verbosity": "medium"},
            "store": False, "stream": False, "background": False,
            "truncation": "disabled", "service_tier": "default"}


def encoded(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def prepare():
    fixtures, candidates = experiment.load_data()  # both frozen manifests verified first
    plan = []
    for fixture in fixtures:
        for arm in ("unaided", "grounded"):
            packet = experiment.packet(fixture, arm, candidates)
            request = {**copy.deepcopy(SETTINGS), "input": [{"role": "user", "content": [
                {"type": "input_text", "text": encoded(packet).decode().rstrip("\n")}]}]}
            plan.append({"index": len(plan) + 1, "fixture_id": fixture["id"],
                         "arm": arm, "request": request, "request_sha256": digest(encoded(request))})
    if len(plan) != 24:
        raise ValueError("the frozen pilot requires exactly 24 requests")
    for baseline, grounded in zip(plan[::2], plan[1::2]):
        b = json.loads(baseline["request"]["input"][0]["content"][0]["text"])
        g = json.loads(grounded["request"]["input"][0]["content"][0]["text"])
        if experiment.decoded_facts(b) != experiment.decoded_facts(g):
            raise ValueError("quantitative parity failure")
        b.pop("quantitative_evidence")
        g.pop("quantitative_evidence")
        if b != g:
            raise ValueError("non-quantitative packet parity failure")
    return fixtures, candidates, plan


def proposed_manifest():
    _, _, plan = prepare()
    request_bytes = sum(len(encoded(p["request"])) for p in plan)
    # Planning approximation only. No tokenizer/model endpoint is contacted.
    estimated_input = (request_bytes + 3) // 4 + 24 * 64
    output_cap = 24 * SETTINGS["max_output_tokens"]
    cost = (Decimal(estimated_input) * Decimal("0.75") + Decimal(output_cap) * Decimal("4.50")) / 1000000
    return {
        "experiment": "EXP-003", "protocol_version": 2,
        "status": "proposed_not_authorized_for_inference", "provider": "OpenAI",
        "endpoint": ENDPOINT, "model_snapshot": MODEL, "settings": SETTINGS,
        "unsupported_settings": {"seed": "Responses API has no seed field; omitted, reproducibility is not bitwise guaranteed"},
        "model_limits": {"context_tokens": 400000, "max_input_tokens": 272000, "max_output_tokens": 128000},
        "runner_limits": {"max_request_utf8_bytes": 24000, "timeout_seconds": 120,
                          "max_attempts_per_case": 2, "concurrency": 1, "completion_count": 24},
        "ordering": "frozen fixture order, unaided then grounded per fixture; one fresh request per completion",
        "package_sha256": digest((experiment.DIRECTORY / "freeze.json").read_bytes()),
        "prompt_sha256": digest((experiment.DIRECTORY / "prompt.txt").read_bytes()),
        "runner_sha256": digest(Path(__file__).read_bytes()),
        "adapter": "Python standard-library urllib HTTP POST; no SDK, tools, repository mounts or automatic SDK retries",
        "runtime_requirement": "CPython >=3.11; exact local runtime and platform archived at start",
        "resource_estimate": {"method": "UTF-8 request bytes / 4 rounded up + 64 framing tokens/request; estimate, not measured usage",
                              "total_request_bytes": request_bytes,
                              "approximate_input_tokens": estimated_input,
                              "maximum_output_tokens": output_cap,
                              "usd_per_million_input": "0.75", "usd_per_million_output": "4.50",
                              "approximate_usd_at_output_cap": str(cost),
                              "conservative_input_token_planning_bound": request_bytes + 24 * 64,
                              "usd_at_byte_based_input_bound_and_output_cap": str(
                                  (Decimal(request_bytes + 24 * 64) * Decimal("0.75")
                                   + Decimal(output_cap) * Decimal("4.50")) / 1000000),
                              "review_budget_usd": "0.50", "local_gpu_required": False,
                              "nominal_socket_timeout_budget_seconds": 24 * (2 * 120 + 1)},
        "approval_required": ["exact model/configuration", "paid endpoint access", "single pilot execution"],
        "plan": [{k: p[k] for k in ("index", "fixture_id", "arm", "request_sha256")} for p in plan],
        "sources": ["https://developers.openai.com/api/docs/models/gpt-5.4-mini?site_locale=en",
                    "https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5.4",
                    "https://developers.openai.com/api/reference/resources/responses/methods/create"]}


def checked_manifest():
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    if sys.version_info < (3, 11):
        raise ValueError("CPython >=3.11 required")
    manifest = load_json(DIRECTORY / "proposed-manifest.json")
    if manifest != proposed_manifest():
        raise ValueError("manifest/source/package/plan changed; requires reviewed proposal amendment")
    return manifest


class NoCompletionTransportError(Exception):
    """Pre-connect failure: request could not have produced a completion."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class OpenAITransport:
    """Receives only a request body; never fixtures, references or repository paths."""
    def __init__(self, approval):
        raise RuntimeError("Live inference is disabled in the migrated package")
        if not approval:
            raise ValueError("explicit investigator approval required")
        self.key = os.environ.get("OPENAI_API_KEY")
        if not self.key:
            raise ValueError("OPENAI_API_KEY is required after execution approval")
        self.opener = urllib.request.build_opener(NoRedirect())

    def __call__(self, request):
        body = encoded(request)
        http_request = urllib.request.Request(ENDPOINT, data=body, method="POST", headers={
            "Authorization": "Bearer " + self.key, "Content-Type": "application/json"})
        try:
            with self.opener.open(http_request, timeout=120) as response:
                return {"http_status": response.status, "request_id": response.headers.get("x-request-id"),
                        "body": response.read().decode("utf-8")}
        except urllib.error.HTTPError as error:
            # HTTP errors are archived, never retried or silently substituted.
            return {"http_status": error.code, "request_id": error.headers.get("x-request-id"),
                    "body": error.read().decode("utf-8", errors="replace")}
        except urllib.error.URLError as error:
            if isinstance(error.reason, (socket.gaierror, ConnectionRefusedError)):
                raise NoCompletionTransportError("DNS/connect refusal before request delivery") from None
            # Timeouts/disconnects may hide a completion: do not retry.
            raise RuntimeError("transport outcome unknown; stop without retry") from None


class MockTransport:
    """Packet-only fabricated completions, intentionally containing failures."""
    def __init__(self):
        self.calls = 0

    def __call__(self, request):
        self.calls += 1
        packet = json.loads(request["input"][0]["content"][0]["text"])
        answer = {"decision": "abstain", "constraints": None, "reason": "ambiguous",
                  "evidence": {"reason": [packet["cards"][0]["id"]]}}
        content = [{"type": "output_text", "text": json.dumps(answer)}]
        status = "completed"
        if self.calls == 1:
            content[0]["text"] = "synthetic malformed JSON"
        elif self.calls == 2:
            content = [{"type": "refusal", "refusal": "synthetic refusal"}]
        elif self.calls == 3:
            status = "incomplete"
        raw = {"id": f"mock-{self.calls:02d}", "model": MODEL, "status": status,
               "output": [{"type": "message", "role": "assistant", "content": content}],
               "mock_only": True}
        return {"http_status": 200, "request_id": raw["id"], "body": json.dumps(raw)}


def parse_reply(reply):
    """Parse once without repair, follow-up, code-fence stripping or resampling."""
    raw = json.loads(reply["body"], object_pairs_hook=unique_object)
    usage = raw.get("usage")
    if reply["http_status"] != 200 or raw.get("model") != MODEL:
        return None, usage, "HTTP error or unexpected model snapshot", True
    if raw.get("status") != "completed":
        return None, usage, "non-completed response retained", False
    messages = [item for item in raw.get("output", []) if item.get("type") == "message"]
    if len(messages) != 1:
        return None, usage, "expected one assistant message", False
    content = messages[0].get("content", [])
    if len(content) != 1 or content[0].get("type") != "output_text":
        return None, usage, "refusal or non-text completion retained", False
    try:
        return json.loads(content[0]["text"], object_pairs_hook=unique_object), usage, None, False
    except (ValueError, TypeError):
        return None, usage, "unparseable completion retained", False


def usage_cost(usage):
    if not isinstance(usage, dict) or not all(isinstance(usage.get(k), int) and usage[k] >= 0
                                            for k in ("input_tokens", "output_tokens")):
        return None
    # Conservative uncached rate estimate. Actual invoice/caching can differ.
    return str((Decimal(usage["input_tokens"]) * Decimal("0.75")
                + Decimal(usage["output_tokens"]) * Decimal("4.50")) / 1000000)


def write_json(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def run(output, transport, *, mock_only, approval=None, clock=utc_now, timer=time.monotonic, pause=time.sleep):
    manifest = checked_manifest()
    fixtures, candidates, plan = prepare()
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)  # never overwrite/resume a pilot
    write_json(output / "manifest.json", manifest)
    write_json(output / "runtime.json", {"started_utc": clock(), "mock_only": mock_only,
               "python": sys.version, "platform": platform.platform(),
               "manifest_sha256": digest((DIRECTORY / "proposed-manifest.json").read_bytes())})
    if approval is not None:
        write_json(output / "approval.json", approval)
    responses = {arm: {} for arm in ("unaided", "grounded")}
    attempts = completed = 0
    aborted = False
    for item in plan:
        case = output / f"{item['index']:02d}-{item['arm']}-{item['fixture_id']}"
        case.mkdir()
        with (case / "request.json").open("xb") as stream:
            stream.write(encoded(item["request"]))  # exact bytes sent by the adapter
        for attempt in (1, 2):
            attempts += 1
            start, tick = clock(), timer()
            write_json(case / f"attempt-{attempt}-started.json", {"started_utc": start,
                       "attempt": attempt, "request_sha256": item["request_sha256"]})
            reply, parsed, usage, error = None, None, None, None
            retry = False
            try:
                if len(encoded(item["request"])) > manifest["runner_limits"]["max_request_utf8_bytes"]:
                    raise ValueError("request exceeds reviewed local input bound")
                reply = transport(copy.deepcopy(item["request"]))
                completed += 1
                # Persist exact HTTP body even if parsing or metadata validation fails.
                (case / f"response-{attempt}.txt").write_text(reply["body"])
                parsed, usage, error, aborted = parse_reply(reply)
            except NoCompletionTransportError:
                error = "verified pre-connect failure, no completion"
                retry = attempt == 1
                aborted = not retry
            except Exception as exception:
                # No exception text/key/header is persisted; provider raw bodies are above.
                error = type(exception).__name__ + ": no safe retry"
                aborted = True
            record = {"attempt": attempt, "started_utc": start, "ended_utc": clock(),
                      "latency_seconds": timer() - tick, "mock_only": mock_only,
                      "http_status": reply.get("http_status") if reply else None,
                      "request_id": reply.get("request_id") if reply else None,
                      "usage": usage, "token_counts_available": usage is not None,
                      "estimated_cost_usd": "0" if mock_only else usage_cost(usage),
                      "cost_kind": "mock_zero_no_inference" if mock_only else "uncached_rate_estimate_not_invoice",
                      "error": error, "retry": retry}
            write_json(case / f"attempt-{attempt}.json", record)
            if retry:
                pause(1)
                continue
            responses[item["arm"]][item["fixture_id"]] = parsed
            write_json(case / "parsed.json", parsed)
            break
        if aborted:
            break
    for arm, parsed in responses.items():
        write_json(output / f"{arm}-responses.json", parsed)
    scores = {arm: experiment.score(parsed, fixtures, candidates) for arm, parsed in responses.items()}
    result = {"experiment": "EXP-003", "protocol_version": 2,
              "mode": "mock_dry_run_not_scientific_result" if mock_only else "approved_single_pilot",
              "status": "aborted_preserve_failures" if aborted else "finished_stop_for_review",
              "ended_utc": clock(), "planned_requests": 24, "attempts": attempts,
              "returned_http_responses": completed, "scores": scores,
              "frozen_pilot_outcome": experiment.comparison(scores["unaided"], scores["grounded"])}
    write_json(output / "summary.json", result)
    return result


def check_approval(path):
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    """A procedural gate; an approval file cannot itself confer investigator authority."""
    approval = load_json(path)
    expected = digest((DIRECTORY / "proposed-manifest.json").read_bytes())
    if (approval.get("manifest_sha256") != expected
            or any(approval.get(field) is not True for field in
                   ("model_configuration_approved", "paid_endpoint_approved", "execution_approved"))
            or not isinstance(approval.get("investigator_reference"), str)
            or not approval["investigator_reference"].startswith("https://github.com/mbzuaiciao/treasury-ai-lab/")
            or not isinstance(approval.get("run_id"), str) or not approval["run_id"]):
        raise ValueError("separate investigator/model/configuration/paid-execution approval is required")
    return approval


def main():
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approval", type=Path)
    args = parser.parse_args()
    checked_manifest()
    if args.execute:
        if args.approval is None:
            parser.error("--execute requires separate investigator approval via --approval")
        approval = check_approval(args.approval)
        if args.output.exists():
            parser.error("output already exists; no resume or overwrite")
        # A single-use claim is made before any possible network call. Never auto-resume.
        claim = args.approval.with_name(args.approval.name + ".used")
        write_json(claim, {"run_id": approval["run_id"], "claimed_utc": utc_now()})
        transport = OpenAITransport(approval)
    else:
        transport = MockTransport()
    result = run(args.output, transport, mock_only=args.dry_run,
                 approval=approval if args.execute else None)
    print(json.dumps({"mode": result["mode"], "attempts": result["attempts"],
                      "status": result["status"], "outcome": result["frozen_pilot_outcome"]}))


if __name__ == "__main__":
    main()
