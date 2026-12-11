#!/usr/bin/env python3
"""One explicitly budgeted DeepSeek comparison, no retries or agent tools.

Credentials stay in memory. Every paid attempt is reserved on disk before the
request; an interrupted/unknown attempt is never silently repeated on restart.
Prices below are the official Flash USD/token prices checked 2026-12-11.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import fcntl
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request

from benchmark_local_models import OPTIONS, SCHEMA, SYSTEM, score
from training_guard import atomic_json

ENDPOINT = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-flash"


def credential() -> str:
    key = os.environ.get("DEEPSEEK_API_KEY")
    if key:
        return key
    # Target only DeepSeek. Do not export other accounts or persist the result.
    accounts = json.loads(subprocess.check_output(["opencode", "auth", "export", "deepseek"], text=True))
    for account in accounts:
        if account.get("integrationID") == "deepseek" and account.get("active"):
            value = account.get("value", {})
            if value.get("type") in ("api", "key") and value.get("key"):
                return value["key"]
    raise RuntimeError("No active direct DeepSeek API credential")


def request_body(case: dict) -> dict:
    # DeepSeek JSON mode has no identical grammar API. Supply the same schema as
    # text instead. This adapter difference is recorded in the protocol/report.
    return {"model": MODEL, "messages": [{"role": "system", "content": SYSTEM + "\nJSON Schema:\n" + json.dumps(SCHEMA, ensure_ascii=False)},
                                          {"role": "user", "content": json.dumps(case["input"], ensure_ascii=False, separators=(",", ":"))}],
            "response_format": {"type": "json_object"}, "thinking": {"type": "disabled"},
            "temperature": 0, "top_p": 1, "presence_penalty": 0, "frequency_penalty": 0,
            "max_tokens": OPTIONS["num_predict"], "stream": True, "stream_options": {"include_usage": True}}


def reserve_cost(body: dict) -> float:
    # Byte-level upper allowance plus framing margin; no cache discount assumed.
    input_allowance = len(json.dumps(body, ensure_ascii=False).encode()) + 2000
    return (input_allowance * .30 + body["max_tokens"] * 1.20) / 1e6


def usage_cost(usage: dict, started: float) -> dict:
    prompt = usage["prompt_tokens"]
    completion = usage["completion_tokens"]
    hits = usage.get("prompt_cache_hit_tokens", usage.get("prompt_tokens_details", {}).get("cached_tokens", 0))
    miss = prompt - hits
    peak = (miss * .30 + hits * .006 + completion * 1.20) / 1e6
    dt = datetime.fromtimestamp(started, timezone.utc)
    # Outside the peak windows it is unconditionally off-peak; holidays could
    # only reduce price further inside those weekday windows.
    is_peak_window = dt.weekday() < 5 and (1 <= dt.hour < 4 or 6 <= dt.hour < 10)
    return {"usd": peak if is_peak_window else peak / 2, "peak_upper_usd": peak,
            "pricing": "peak-window upper bound" if is_peak_window else "off-peak", "cache_hit_tokens": hits}


def call(key: str, body: dict) -> dict:
    req = urllib.request.Request(ENDPOINT, json.dumps(body, ensure_ascii=False).encode(),
                                 {"Content-Type": "application/json", "Authorization": "Bearer " + key})
    start = time.perf_counter()
    first, response_id, actual_model, finish = None, None, None, None
    pieces: list[str] = []
    thinking: list[str] = []
    usage: dict = {}
    with urllib.request.urlopen(req, timeout=180) as response:
        for line in response:
            text = line.decode().strip()
            if not text.startswith("data:"):
                continue
            data = text[5:].strip()
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            if chunk.get("error"):
                raise RuntimeError("DeepSeek returned an error during stream")
            response_id = chunk.get("id", response_id)
            actual_model = chunk.get("model", actual_model)
            if chunk.get("usage"):
                usage = chunk["usage"]
            for choice in chunk.get("choices", []):
                delta = choice.get("delta", {})
                if delta.get("content"):
                    first = first if first is not None else time.perf_counter() - start
                    pieces.append(delta["content"])
                if delta.get("reasoning_content"):
                    thinking.append(delta["reasoning_content"])
                if choice.get("finish_reason"):
                    finish = choice["finish_reason"]
    return {"response": "".join(pieces), "thinking": "".join(thinking), "wall_sec": time.perf_counter() - start,
            "first_content_sec": first, "usage": usage, "response_id": response_id, "served_model": actual_model,
            "finish_reason": finish}


def run(source: Path, output: Path, limit: float) -> None:
    output.mkdir(parents=True, exist_ok=True)
    with (output / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _run_once(source, output, limit)


def _run_once(source: Path, output: Path, limit: float) -> None:
    if not 0 < limit <= .15:
        raise ValueError("This experiment is authorized for at most $0.15")
    cases = json.loads((source / "cases.json").read_text())
    if len(cases) != 24:
        raise RuntimeError("Only the approved fixed 24 cases are allowed")
    key = credential()
    output.mkdir(parents=True, exist_ok=True)
    ledger_path = output / "budget.json"
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {"limit_usd": limit, "approved_cases": 24, "attempts": {}}
    if ledger["limit_usd"] != limit:
        raise RuntimeError("Do not change the budget during the experiment")
    atomic_json(output / "protocol.json", {"models": [MODEL], "options": OPTIONS, "system": SYSTEM, "schema": SCHEMA,
                "endpoint": ENDPOINT, "thinking": False, "response_format": "json_object with schema supplied as text",
                "native_schema_enforcement": False, "source": str(source), "cases_sha256": hashlib.sha256((source / "cases.json").read_bytes()).hexdigest(),
                "price_source": "https://api-docs.deepseek.com/quick_start/pricing/", "price_checked": "2026-12-11", "limit_usd": limit})
    for case in cases:
        if case["id"] in ledger["attempts"]:
            continue  # Completed or uncertain: never issue a second paid attempt.
        body = request_body(case)
        reservation = reserve_cost(body)
        spent = sum(row.get("peak_upper_usd", row["reserved_usd"]) for row in ledger["attempts"].values())
        if spent + reservation > limit:
            raise RuntimeError("Budget cap reached before next request")
        entry = {"status": "started", "reserved_usd": reservation, "at": time.time()}
        ledger["attempts"][case["id"]] = entry
        atomic_json(ledger_path, ledger)
        try:
            result = call(key, body)
        except Exception as error:
            entry.update(status="uncertain_no_retry", error_type=type(error).__name__)
            atomic_json(ledger_path, ledger)
            # No response body or request headers in logs; credentials stay private.
            print(f"{case['id']}: request failed ({type(error).__name__}); reserved cost retained, no retry", flush=True)
            raise RuntimeError("Stopped after uncertain paid request; inspect ledger") from None
        if not result["usage"]:
            entry["status"] = "usage_missing_no_retry"
            atomic_json(ledger_path, ledger)
            raise RuntimeError("No usage returned; keep reservation and stop")
        cost = usage_cost(result["usage"], entry["at"])
        entry.update(status="completed", **cost)
        record = {**result, "model": MODEL, "case_id": case["id"], "kind": case["kind"], "backend": "remote_api",
                  "score": score(case, result["response"]), "cost": cost,
                  "api": {"done_reason": "length" if result["finish_reason"] == "length" else "stop", "eval_count": result["usage"]["completion_tokens"],
                          "prompt_eval_count": result["usage"]["prompt_tokens"]},
                  "peak_ollama_rss_bytes": 0, "peak_model_allocation_bytes": 0, "peak_model_gpu_bytes": 0}
        atomic_json(output / "responses" / f"{MODEL}_{case['id']}.json", record)
        atomic_json(ledger_path, ledger)
        total = sum(row.get("usd", row["reserved_usd"]) for row in ledger["attempts"].values())
        print(f"{case['id']}: {result['wall_sec']:.1f}s, {record['score']['metric_correct']}/10, cost ${cost['usd']:.6f}, total ${total:.6f}", flush=True)
    atomic_json(output / "completed.json", {"at": time.time(), "attempts": len(ledger["attempts"]),
                "actual_usd": sum(row.get("usd", row["reserved_usd"]) for row in ledger["attempts"].values()),
                "peak_upper_usd": sum(row.get("peak_upper_usd", row["reserved_usd"]) for row in ledger["attempts"].values())})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--budget-usd", type=float, required=True)
    args = parser.parse_args()
    run(args.source, args.out, args.budget_usd)
