"""Meta-specific EXP-003 preparation. Mock-only unless separately approved."""
import argparse
import copy
from decimal import Decimal
import json
import os
from pathlib import Path
import re
import shlex
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from treasury_ai import exp003_runner as archived

experiment = archived.experiment
ROOT = experiment.v1.ROOT
PREVIOUS_DIRECTORY = experiment.v1.DIRECTORY / "meta-preparation"
PREVIOUS_MANIFEST_SHA256 = "74b66f4c50945a801a5c16c4cc692a2f63372dc9217d3c26f0542c0fc997afce"
DIRECTORY = PREVIOUS_DIRECTORY / "v2"
MODEL = "muse-spark-1.3"
BASE_URL = "https://api.meta.ai/v1"
ENDPOINT = BASE_URL + "/responses"
ENV_NAMES = ("METIS_PROVIDER", "METIS_MODEL", "METIS_META_BASE_URL", "METIS_META_API_KEY")
SETTINGS = {"model": MODEL, "reasoning": {"effort": "low"}, "temperature": 0,
            "top_p": 1, "max_output_tokens": 2048, "tools": [],
            "text": {"format": {"type": "text"}}, "store": False, "stream": False,
            "background": False, "truncation": "disabled", "service_tier": "default"}
encoded, digest, write_json = archived.encoded, archived.digest, archived.write_json


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)


def configure_local_ignore(root=ROOT):
    result = git(root, "rev-parse", "--git-path", "info/exclude")
    if result.returncode:
        raise ValueError("Git local exclude unavailable")
    path = Path(result.stdout.decode().strip())
    if not path.is_absolute():
        path = Path(root) / path
    text = path.read_text() if path.exists() else ""
    missing = [rule for rule in (".env", ".env.*", "!.env.example") if rule not in text.splitlines()]
    if missing:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.rstrip("\n") + "\n\n# Local EXP-003 credentials\n" + "\n".join(missing) + "\n")


def assert_env_ignored(path=ROOT / ".env", root=ROOT):
    # Fail before opening credentials, including files tracked despite ignore rules.
    relative = os.path.relpath(Path(path).resolve(), Path(root).resolve())
    if relative.startswith(".."):
        raise ValueError("dotenv must stay inside the local checkout")
    if git(root, "ls-files", "--error-unmatch", "--", relative).returncode == 0:
        raise ValueError("dotenv is tracked; credentials must not be loaded")
    if git(root, "check-ignore", "--quiet", "--", relative).returncode != 0:
        raise ValueError("dotenv is not ignored; run --configure-local-ignore first")


def load_credentials(path=ROOT / ".env", environ=None, root=ROOT):
    """Allowlisted dotenv subset; no shell evaluation, expansion or environment mutation."""
    assert_env_ignored(path, root)
    environment = os.environ if environ is None else environ
    values = {name: environment[name] for name in ENV_NAMES if name in environment}
    if Path(path).is_file():
        seen = set()
        with Path(path).open() as stream:
            for line in stream:
                match = re.match(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$", line)
                if not match or match[1] not in ENV_NAMES:
                    continue
                name = match[1]
                if name in environment:  # existing environment wins, including an empty value
                    continue
                if name in seen:
                    raise ValueError("duplicate credential configuration name")
                seen.add(name)
                try:
                    tokens = shlex.split(match[2], comments=True, posix=True)
                except ValueError:
                    raise ValueError("unsupported dotenv syntax; values are never displayed") from None
                if len(tokens) > 1:
                    raise ValueError("dotenv values containing spaces must be quoted")
                values[name] = tokens[0] if tokens else ""
    expected = {"METIS_PROVIDER": "meta", "METIS_MODEL": MODEL, "METIS_META_BASE_URL": BASE_URL}
    for name, default in expected.items():
        configured = values.get(name, default).strip()
        if name.endswith("BASE_URL"):
            configured = configured.rstrip("/")
        if configured != default:
            raise ValueError("local provider/model/endpoint differs from the reviewed Meta manifest")
    key = values.get("METIS_META_API_KEY", "").strip()
    if not key or key == "replace-with-local-meta-api-key" or any(c in key for c in "\r\n"):
        raise ValueError("METIS_META_API_KEY must be set locally after execution approval")
    return key


def prepare():
    fixtures, candidates, old_plan = archived.prepare()
    plan = []
    for old in old_plan:
        request = {**copy.deepcopy(SETTINGS), "input": copy.deepcopy(old["request"]["input"])}
        plan.append({**old, "request": request, "request_sha256": digest(encoded(request))})
    return fixtures, candidates, plan


def proposed_manifest():
    _, _, plan = prepare()
    size = sum(len(encoded(p["request"])) for p in plan)
    approximate_input, bound_input = (size + 3) // 4 + 24 * 64, size + 24 * 64
    output_cap = 24 * SETTINGS["max_output_tokens"]
    def price(tokens):
        return str((Decimal(tokens) * Decimal("1.25") + Decimal(output_cap) * Decimal("4.25")) / 1000000)
    return {"experiment": "EXP-003", "protocol_version": 2, "provider_configuration_version": 2,
            "provider": "Meta Model API", "status": "proposed_not_authorized_prior_approval_consumed",
            "amendment_issue": 12,
            "previous_manifest": {"path": "experiments/003-policy-interpretation/meta-preparation/proposed-manifest.json",
                                  "sha256": PREVIOUS_MANIFEST_SHA256},
            "request_change": "Omit tool_choice; retain empty tools list; all other request fields unchanged",
            "endpoint": ENDPOINT, "model_identifier": MODEL,
            "snapshot_limitation": "Published version identifier only; no dated immutable snapshot established by documentation. Server weights may change.",
            "settings": SETTINGS, "credential_variable_names": list(ENV_NAMES),
            "unsupported_or_omitted_settings": {"reasoning_none": "unsupported, low selected instead",
                "seed": "no supported seed established; omitted", "verbosity": "not implemented; omitted",
                "tool_choice": "omitted; only auto is supported when supplied; no tools are available"},
            "model_limits": {"context_tokens": 1048576, "configured_output_tokens": 2048,
                             "published_max_output_tokens": None},
            "runner_limits": {"max_request_utf8_bytes": 24000, "timeout_seconds": 120,
                              "max_attempts_per_case": 2, "concurrency": 1, "completion_count": 24},
            "package_sha256": digest((experiment.DIRECTORY / "freeze.json").read_bytes()),
            "prompt_sha256": digest((experiment.DIRECTORY / "prompt.txt").read_bytes()),
            "runner_sha256": digest(Path(__file__).read_bytes()),
            "preserved_OpenAI_runner_sha256": digest(Path(archived.__file__).read_bytes()),
            "ordering": "unchanged frozen fixture order, unaided then grounded per fixture",
            "entitlement": "Standard pay-as-you-go publicly documented; account access unverified, no live probe",
            "resource_estimate": {"method": "request bytes/4 + 64 framing tokens/request; not measured model usage",
                "total_request_bytes": size, "approximate_input_tokens": approximate_input,
                "byte_based_input_planning_bound": bound_input, "maximum_output_tokens_including_reasoning": output_cap,
                "usd_per_million_input": "1.25", "usd_per_million_output": "4.25",
                "approximate_usd_at_output_cap": price(approximate_input),
                "usd_at_byte_based_input_bound_and_output_cap": price(bound_input),
                "review_budget_usd": "0.50", "local_gpu_required": False},
            "approval_required": ["Meta exact model/settings and snapshot limitation", "paid Meta endpoint", "single Meta pilot"],
            "plan": [{k: p[k] for k in ("index", "fixture_id", "arm", "request_sha256")} for p in plan],
            "sources": ["https://dev.meta.ai/docs/api-reference/responses/create-response",
                        "https://dev.meta.ai/docs/api-reference/responses/schemas",
                        "https://dev.meta.ai/docs/muse-spark", "https://dev.meta.ai/docs/protocols/responses",
                        "https://dev.meta.ai/docs/reasoning", "https://dev.meta.ai/docs/pricing-rate-limits"],
            "Metis_reference": {"path": "backend/metis/reasoning/harness.py",
                "commit": "b415b9ce003b9b4f27849333829b626f630f0d3b",
                "sha256": "ee6a46b626c4784cfda72ccecfa6564fde6695fbf17fc53db307ce25a0793fa1"}}


def checked_manifest():
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    archived.checked_manifest()  # archived preparation must also stay intact
    if digest((PREVIOUS_DIRECTORY / "proposed-manifest.json").read_bytes()) != PREVIOUS_MANIFEST_SHA256:
        raise ValueError("prior Meta manifest changed; historical provenance must remain intact")
    proposed = experiment.v1.load_json(DIRECTORY / "proposed-manifest.json")
    if proposed != proposed_manifest():
        raise ValueError("Meta manifest/source/package/plan changed; review required")
    return proposed


def redact(text, key):
    if not key:
        return text
    for value in sorted({key, json.dumps(key)[1:-1], urllib.parse.quote(key, safe=""),
                         urllib.parse.quote_plus(key)}, key=len, reverse=True):
        text = text.replace(value, "[REDACTED]")
    return re.sub(r"(?i)Bearer\s+[^\s\"'<>]+", "Bearer [REDACTED]", text)


class MetaTransport:
    def __init__(self, approval, *, env_path=ROOT / ".env"):
        raise RuntimeError("Live inference is disabled in the migrated package")
        if not approval or approval.get("provider") != "Meta Model API":
            raise ValueError("separate Meta execution approval required")
        self._key = load_credentials(env_path)
        self._opener = urllib.request.build_opener(archived.NoRedirect())

    def __call__(self, request):
        http = urllib.request.Request(ENDPOINT, data=encoded(request), method="POST", headers={
            "Authorization": "Bearer " + self._key, "Content-Type": "application/json"})
        try:
            with self._opener.open(http, timeout=120) as response:
                result = {"http_status": response.status, "request_id": response.headers.get("x-request-id"),
                          "body": response.read().decode("utf-8")}
        except urllib.error.HTTPError as error:
            try:
                result = {"http_status": error.code, "request_id": error.headers.get("x-request-id"),
                          "body": error.read().decode("utf-8", errors="replace")}
            finally:
                error.close()
        except urllib.error.URLError as error:
            if isinstance(error.reason, (socket.gaierror, ConnectionRefusedError)):
                raise archived.NoCompletionTransportError("verified pre-connect failure") from None
            raise RuntimeError("transport outcome unknown; no retry") from None
        # Provider bodies/IDs may echo credentials. Redact before the runner can persist them.
        result["body"] = redact(result["body"], self._key)
        if result["request_id"] is not None:
            result["request_id"] = redact(result["request_id"], self._key)
        return result


class MockTransport(archived.MockTransport):
    def __call__(self, request):
        result = super().__call__(request)
        raw = json.loads(result["body"])
        raw["model"] = MODEL
        result["body"] = json.dumps(raw)
        return result


def parse_reply(reply):
    # Reuse the original parser without mutating its globals or altering output text.
    raw = json.loads(reply["body"], object_pairs_hook=archived.unique_object)
    if raw.get("model") != MODEL:
        return None, raw.get("usage"), "unexpected Meta model identifier", True
    raw["model"] = archived.MODEL  # local metadata bridge only, actual raw response stays archived
    return archived.parse_reply({**reply, "body": json.dumps(raw)})


def usage_cost(usage):
    if not isinstance(usage, dict) or not all(type(usage.get(k)) is int and usage[k] >= 0
                                            for k in ("input_tokens", "output_tokens")):
        return None
    return str((Decimal(usage["input_tokens"]) * Decimal("1.25")
                + Decimal(usage["output_tokens"]) * Decimal("4.25")) / 1000000)


def run(output, transport, *, mock_only, approval=None, clock=archived.utc_now,
        timer=time.monotonic, pause=time.sleep):
    manifest = checked_manifest()
    fixtures, candidates, plan = prepare()
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "manifest.json", manifest)
    write_json(output / "runtime.json", {"started_utc": clock(), "mock_only": mock_only,
               "provider": "Meta Model API", "python": sys.version,
               "manifest_sha256": digest((DIRECTORY / "proposed-manifest.json").read_bytes())})
    if approval is not None:
        write_json(output / "approval.json", approval)
    responses = {arm: {} for arm in ("unaided", "grounded")}
    attempts = returned = 0
    aborted = False
    for item in plan:
        case = output / f"{item['index']:02d}-{item['arm']}-{item['fixture_id']}"
        case.mkdir()
        with (case / "request.json").open("xb") as stream:
            stream.write(encoded(item["request"]))
        for attempt in (1, 2):
            attempts += 1
            start, tick = clock(), timer()
            write_json(case / f"attempt-{attempt}-started.json", {"started_utc": start,
                       "attempt": attempt, "request_sha256": item["request_sha256"]})
            reply, parsed, usage, error, retry = None, None, None, None, False
            try:
                if len(encoded(item["request"])) > 24000:
                    raise ValueError("request exceeds reviewed input bound")
                reply = transport(copy.deepcopy(item["request"]))
                returned += 1
                (case / f"response-{attempt}.txt").write_text(reply["body"])
                parsed, usage, error, aborted = parse_reply(reply)
            except archived.NoCompletionTransportError:
                error, retry = "verified pre-connect failure", attempt == 1
                aborted = not retry
            except Exception:
                error, aborted = "request failed; no safe retry", True
            write_json(case / f"attempt-{attempt}.json", {"attempt": attempt, "started_utc": start,
                "ended_utc": clock(), "latency_seconds": timer() - tick, "mock_only": mock_only,
                "http_status": reply.get("http_status") if reply else None,
                "request_id": reply.get("request_id") if reply else None, "usage": usage,
                "estimated_cost_usd": "0" if mock_only else usage_cost(usage),
                "cost_kind": "mock_zero" if mock_only else "uncached_rate_estimate_not_invoice",
                "error": error, "retry": retry})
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
    result = {"experiment": "EXP-003", "protocol_version": 2, "provider": "Meta Model API",
              "mode": "mock_dry_run_not_scientific_result" if mock_only else "approved_single_Meta_pilot",
              "status": "aborted_preserve_failures" if aborted else "finished_stop_for_review",
              "ended_utc": clock(), "planned_requests": 24, "attempts": attempts,
              "returned_http_responses": returned, "scores": scores,
              "frozen_pilot_outcome": experiment.comparison(scores["unaided"], scores["grounded"])}
    write_json(output / "summary.json", result)
    return result


def check_approval(path):
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    approval = experiment.v1.load_json(path)
    if not isinstance(approval, dict):
        raise ValueError("Meta approval must be a structured record")
    expected = digest((DIRECTORY / "proposed-manifest.json").read_bytes())
    if (approval.get("provider") != "Meta Model API" or approval.get("model_identifier") != MODEL
            or approval.get("manifest_sha256") != expected
            or any(approval.get(field) is not True for field in
                   ("model_configuration_approved", "paid_endpoint_approved", "execution_approved",
                    "snapshot_limitation_accepted"))
            or not isinstance(approval.get("run_id"), str)
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", approval["run_id"])
            or not re.fullmatch(r"https://github\.com/mbzuaiciao/treasury-ai-lab/(?:issues|pull)/\d+(?:#[A-Za-z0-9_-]+)?",
                                str(approval.get("investigator_reference", "")))):
        raise ValueError("new exact Meta manifest/execution approval required; OpenAI approval is superseded")
    fields = ("provider", "model_identifier", "manifest_sha256", "model_configuration_approved",
              "paid_endpoint_approved", "execution_approved", "snapshot_limitation_accepted",
              "run_id", "investigator_reference")
    return {field: approval[field] for field in fields}


def main():
    raise RuntimeError("Historical runner only: use pinned checkout for offline verification; live execution is disabled")
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--configure-local-ignore", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--approval", type=Path)
    args = parser.parse_args()
    try:
        if args.configure_local_ignore:
            configure_local_ignore()
            assert_env_ignored()
            print("Local dotenv ignore verified; no credential contents accessed")
            return
        if args.output is None:
            raise ValueError("new --output directory required")
        checked_manifest()
        if args.execute:
            if args.approval is None:
                raise ValueError("separate Meta investigator approval required")
            approval = check_approval(args.approval)
            if args.output.exists():
                raise ValueError("output exists; no overwrite or resume")
            write_json(args.approval.with_name(args.approval.name + ".used"),
                       {"provider": "Meta Model API", "run_id": approval["run_id"], "claimed_utc": archived.utc_now()})
            transport = MetaTransport(approval)
        else:
            approval, transport = None, MockTransport()  # never load .env in mock mode
        result = run(args.output, transport, mock_only=args.dry_run, approval=approval)
        print(json.dumps({"mode": result["mode"], "attempts": result["attempts"],
                          "status": result["status"], "outcome": result["frozen_pilot_outcome"]}))
    except Exception:
        # Never print exception/provider/env values, headers, or a traceback with secrets.
        parser.exit(1, "Meta runner stopped; check reviewed configuration/approval and sanitized local records.\n")


if __name__ == "__main__":
    main()
