#!/usr/bin/env python3
"""Self-contained local Smoke Evaluation & Latency Benchmark for UnimeType Transliteration 2.0 (`v2.6`).

Evaluates any OpenAI-compatible local server (LM Studio, Ollama, `llama-server`, `mlx-lm`, vLLM)
on `eval/smoke_60.jsonl` across all 12 languages / 13 modes, protected-span boundary safety,
blind-typing typo repair, dynamic `lexicon` terms, and `reconvert` homophone cycling.

Usage:
    python3 eval/eval_local.py --base-url http://127.0.0.1:1234/v1
    python3 eval/eval_local.py --base-url http://127.0.0.1:11434/v1 --model transliteration-2.0-4b
    python3 eval/eval_local.py --base-url http://127.0.0.1:8080/v1 --save eval/results_latest.json
"""

from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
import unicodedata
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unimetype_translit import LocalTranslitClient  # noqa: E402

_CJK_CHAR = r"\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
_CJK_TO_ASCII_SPACE_RE = re.compile(rf"(?<=[{_CJK_CHAR}])\s+(?=[A-Za-z0-9#@\\/._-])")
_ASCII_TO_CJK_SPACE_RE = re.compile(rf"(?<=[A-Za-z0-9%])\s+(?=[{_CJK_CHAR}])")


def _normalize_relaxed(text: str) -> str:
    """Normalize punctuation width and optional CJK-Latin boundary spacing (`Pangu spacing`)."""
    norm = unicodedata.normalize("NFKC", text.strip())
    norm = (
        norm.replace("，", ",")
        .replace("،", ",")
        .replace("、", ",")
        .replace("。", ".")
        .replace("？", "?")
        .replace("؟", "?")
        .replace("！", "!")
    )
    norm = re.sub(r",\s*", ", ", norm)
    norm = " ".join(norm.split())
    norm = _CJK_TO_ASCII_SPACE_RE.sub("", norm)
    norm = _ASCII_TO_CJK_SPACE_RE.sub("", norm)
    return norm.rstrip(".")


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = (len(sorted_vals) - 1) * (pct / 100.0)
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (idx - lo)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the 60-case real-world blind-typing smoke benchmark.")
    parser.add_argument("--dataset", default=str(REPO_ROOT / "eval" / "smoke_60.jsonl"), help="Path to JSONL benchmark")
    parser.add_argument("--base-url", default="http://127.0.0.1:1234/v1", help="OpenAI-compatible server URL")
    parser.add_argument("--model", default=None, help="Model ID (auto-detected if omitted)")
    parser.add_argument("--api-key", default=None, help="Optional API key / token")
    parser.add_argument("--limit", type=int, default=0, help="Run only the first N cases (0 = all)")
    parser.add_argument("--save", default=None, help="Optional path to write detailed JSON report")
    parser.add_argument("--show-failures", action="store_true", help="Print every non-matching prediction")
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    cases = [
        json.loads(line)
        for line in dataset_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if args.limit > 0:
        cases = cases[: args.limit]

    client = LocalTranslitClient(base_url=args.base_url, model=args.model, api_key=args.api_key, timeout=60.0)
    model_id = client.resolve_model()

    # Warm-up single call so cold Metal/CUDA shader compilation doesn't skew P50/P95
    client.convert("nihao", primary_language="chinese")

    print(f"Running {len(cases)} cases against `{model_id}` @ {client.base_url} ...\n")

    exact_hits = 0
    relaxed_hits = 0
    span_total = 0
    span_preserved = 0
    latencies: list[float] = []
    by_category: dict[str, list[bool]] = {}
    records: list[dict[str, Any]] = []

    for idx, case in enumerate(cases, start=1):
        res = client.convert(
            case["input"],
            primary_language=case["primary_language"],
            enabled_languages=case.get("enabled_languages"),
            operation=case.get("operation", "convert"),
            japanese_output_style=case.get("japanese_output_style", "natural"),
            context=case.get("context"),
            rejected_outputs=case.get("rejected_outputs"),
            lexicon=case.get("lexicon"),
        )
        latencies.append(res.elapsed_ms)

        accepted: list[str] = case["accepted_outputs"]
        is_exact = res.output in accepted
        pred_norm = _normalize_relaxed(res.output)
        is_relaxed = is_exact or any(pred_norm == _normalize_relaxed(ref) for ref in accepted)

        protected: list[str] = case.get("protected_spans") or []
        missing_spans = [sp for sp in protected if sp not in res.output]
        span_total += len(protected)
        span_preserved += len(protected) - len(missing_spans)

        # If a protected span was corrupted, disqualify relaxed match as well
        if missing_spans:
            is_exact = False
            is_relaxed = False

        if is_exact:
            exact_hits += 1
        if is_relaxed:
            relaxed_hits += 1

        cat = case.get("category", "general")
        by_category.setdefault(cat, []).append(is_relaxed)

        rec = {
            "id": case["id"],
            "category": cat,
            "language": case["primary_language"],
            "input": case["input"],
            "prediction": res.output,
            "accepted_outputs": accepted,
            "exact_match": is_exact,
            "relaxed_match": is_relaxed,
            "missing_protected_spans": missing_spans,
            "elapsed_ms": res.elapsed_ms,
        }
        records.append(rec)

        status = "PASS" if is_relaxed else "MISS"
        if args.show_failures and not is_relaxed:
            print(f"[{idx:02d}/{len(cases)}] {status} ({case['id']} · {res.elapsed_ms:.0f} ms)")
            print(f"  input   : {case['input']}")
            print(f"  expected: {accepted[0]}")
            print(f"  got     : {res.output}")
            if missing_spans:
                print(f"  corrupted spans: {missing_spans}")

    lat_sorted = sorted(latencies)
    n = len(cases)
    p50 = _percentile(lat_sorted, 50)
    p95 = _percentile(lat_sorted, 95)
    mean_ms = statistics.mean(latencies) if latencies else 0.0
    span_rate = (100.0 * span_preserved / span_total) if span_total else 100.0

    print("\n### Summary")
    print(f"- **Model**: `{model_id}`")
    print(f"- **Exact Accuracy**: **{exact_hits}/{n} ({100.0 * exact_hits / n:.1f}%)**")
    print(f"- **Punctuation-Normalized Accuracy**: **{relaxed_hits}/{n} ({100.0 * relaxed_hits / n:.1f}%)**")
    print(f"- **Protected-Span Preservation**: **{span_preserved}/{span_total} ({span_rate:.1f}%)**")
    print(f"- **End-to-End Latency**: P50 **{p50:.0f} ms** · P95 **{p95:.0f} ms** · Mean **{mean_ms:.0f} ms**\n")

    print("| Category | Passed | Rate |")
    print("| --- | ---: | ---: |")
    for cat, vals in by_category.items():
        passed = sum(1 for v in vals if v)
        print(f"| `{cat}` | {passed}/{len(vals)} | {100.0 * passed / len(vals):.1f}% |")

    if args.save:
        out_path = Path(args.save)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        summary_doc = {
            "model": model_id,
            "base_url": client.base_url,
            "cases": n,
            "exact_hits": exact_hits,
            "exact_accuracy": round(100.0 * exact_hits / n, 2),
            "relaxed_hits": relaxed_hits,
            "relaxed_accuracy": round(100.0 * relaxed_hits / n, 2),
            "protected_spans_preserved": span_preserved,
            "protected_spans_total": span_total,
            "latency_ms": {
                "p50": round(p50, 1),
                "p95": round(p95, 1),
                "mean": round(mean_ms, 1),
            },
            "records": records,
        }
        out_path.write_text(json.dumps(summary_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nSaved detailed report to {out_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
