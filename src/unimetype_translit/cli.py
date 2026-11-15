"""Command-line interface for UnimeType Transliteration 2.0 (`v2.6`) local endpoints."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
from typing import Sequence

from .protocol import (
    LocalTranslitClient,
    build_short_protocol_message,
    matches_short_protocol_model,
    normalize_language,
)

DEFAULT_ENDPOINTS: tuple[tuple[str, str], ...] = (
    ("LM Studio", "http://127.0.0.1:1234/v1"),
    ("Ollama", "http://127.0.0.1:11434/v1"),
    ("llama-server / MLX", "http://127.0.0.1:8080/v1"),
)


def _discover_endpoint(explicit_url: str | None) -> str:
    if explicit_url:
        return explicit_url
    env_url = os.environ.get("UNIMETYPE_LOCAL_URL")
    if env_url:
        return env_url
    for _, url in DEFAULT_ENDPOINTS:
        client = LocalTranslitClient(base_url=url, timeout=1.5)
        try:
            models = client.list_models()
            if models:
                return url
        except Exception:
            continue
    return DEFAULT_ENDPOINTS[0][1]


def _cmd_convert(args: argparse.Namespace) -> int:
    primary = normalize_language(args.lang)
    lexicon = None
    if args.glossary:
        lexicon = [{"preferred": term.strip()} for term in args.glossary if term.strip()]

    if args.dry_run:
        wire = build_short_protocol_message(
            args.text,
            primary_language=primary,
            operation="reconvert" if args.rejected else "convert",
            japanese_output_style=args.ja_style,
            context=args.context,
            rejected_outputs=args.rejected,
            lexicon=lexicon,
        )
        print(wire)
        return 0

    url = _discover_endpoint(args.base_url)
    client = LocalTranslitClient(base_url=url, model=args.model, api_key=args.api_key)
    res = client.convert(
        args.text,
        primary_language=primary,
        operation="reconvert" if args.rejected else "convert",
        japanese_output_style=args.ja_style,
        context=args.context,
        rejected_outputs=args.rejected,
        lexicon=lexicon,
    )
    if args.json:
        print(
            json.dumps(
                {
                    "output": res.output,
                    "exhausted": res.exhausted,
                    "elapsed_ms": res.elapsed_ms,
                    "model": res.model,
                    "base_url": client.base_url,
                    "wire_message": json.loads(res.wire_message),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(res.output)
        if args.verbose:
            sys.stderr.write(
                f"[{res.model} @ {client.base_url} · {res.elapsed_ms:.1f} ms]\n"
            )
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    targets = [("Custom", args.base_url)] if args.base_url else list(DEFAULT_ENDPOINTS)
    found_any = False
    for label, url in targets:
        client = LocalTranslitClient(base_url=url, api_key=args.api_key, timeout=2.5)
        try:
            models = client.list_models()
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403):
                found_any = True
                print(
                    f"[!] {label:<18} {url:<28} online (authentication required — pass --api-key or export LM_API_TOKEN)"
                )
            else:
                print(f"[-] {label:<18} {url:<28} HTTP {exc.code}")
            continue
        except Exception as exc:
            print(f"[-] {label:<18} {url:<28} unreachable ({exc.__class__.__name__})")
            continue

        found_any = True
        print(f"[+] {label:<18} {url:<28} online ({len(models)} model(s))")
        for mid in models:
            short_ok = matches_short_protocol_model(mid)
            badge = "short-v3 auto-detected" if short_ok else "rename to include 'transliteration-2.0'"
            print(f"    - {mid}  [{badge}]")

    if not found_any:
        print(
            "\nNo active local endpoint detected. Start LM Studio (:1234), Ollama (:11434), "
            "or run one of the launchers in `runtimes/`.",
            file=sys.stderr,
        )
        return 1
    return 0


def _cmd_repl(args: argparse.Namespace) -> int:
    primary = normalize_language(args.lang)
    url = _discover_endpoint(args.base_url)
    client = LocalTranslitClient(base_url=url, model=args.model, api_key=args.api_key)
    model_id = client.resolve_model()
    print(f"Connected to {model_id} @ {client.base_url} (language: {primary})")
    print("Type romanized text to convert, `/r` to cycle reconvert alternatives, or `/q` to quit.\n")

    last_input: str | None = None
    rejected: list[str] = []

    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not raw:
            continue
        if raw in ("/q", "/quit", "exit"):
            return 0
        if raw == "/r":
            if not last_input:
                print("Nothing to reconvert yet.")
                continue
            res = client.convert(
                last_input,
                primary_language=primary,
                operation="reconvert",
                japanese_output_style=args.ja_style,
                rejected_outputs=rejected,
            )
            print(f"↻ {res.output}  ({res.elapsed_ms:.0f} ms)")
            if not res.exhausted:
                rejected.append(res.output)
            continue

        last_input = raw
        rejected = []
        res = client.convert(
            raw,
            primary_language=primary,
            operation="convert",
            japanese_output_style=args.ja_style,
        )
        rejected.append(res.output)
        print(f"→ {res.output}  ({res.elapsed_ms:.0f} ms)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unimetype-translit",
        description="CLI & diagnostic tool for UnimeType Transliteration 2.0 (v2.6) local models.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_conv = sub.add_parser("convert", help="Convert romanized/ASCII input via unimetype-convert-short-v3")
    p_conv.add_argument("text", help="Romanized or mixed-script input string")
    p_conv.add_argument("-l", "--lang", default="chinese", help="Primary language (e.g. zh, ja, hi, ar, ru, el, vi, es, fr, pt, de, it)")
    p_conv.add_argument("--ja-style", default="natural", choices=["natural", "kana"], help="Japanese output mode")
    p_conv.add_argument("--context", default=None, help="Optional preceding context")
    p_conv.add_argument("--rejected", action="append", default=None, help="Rejected candidate(s) to trigger `reconvert`")
    p_conv.add_argument("--glossary", action="append", default=None, help="Preferred custom term(s) for `lexicon`")
    p_conv.add_argument("--base-url", default=None, help="OpenAI-compatible base URL (auto-discovers :1234 / :11434 / :8080)")
    p_conv.add_argument("-m", "--model", default=None, help="Explicit model identifier")
    p_conv.add_argument("--api-key", default="local", help="API key header (default: local)")
    p_conv.add_argument("--json", action="store_true", help="Emit structured JSON output with latency")
    p_conv.add_argument("--dry-run", action="store_true", help="Print the canonical short-v3 wire JSON without calling a server")
    p_conv.add_argument("-v", "--verbose", action="store_true", help="Print model and latency to stderr")
    p_conv.set_defaults(func=_cmd_convert)

    p_doc = sub.add_parser("doctor", help="Check local LM Studio / Ollama / llama-server / MLX endpoints and short-v3 naming")
    p_doc.add_argument("--base-url", default=None, help="Specific OpenAI-compatible base URL to inspect")
    p_doc.add_argument("--api-key", default=None, help="Optional Bearer token for authenticated local servers")
    p_doc.set_defaults(func=_cmd_doctor)

    p_repl = sub.add_parser("repl", help="Interactive terminal loop with `/r` homophone reconversion")
    p_repl.add_argument("-l", "--lang", default="chinese", help="Primary language")
    p_repl.add_argument("--ja-style", default="natural", choices=["natural", "kana"], help="Japanese output mode")
    p_repl.add_argument("--base-url", default=None, help="OpenAI-compatible base URL")
    p_repl.add_argument("-m", "--model", default=None, help="Explicit model identifier")
    p_repl.add_argument("--api-key", default="local", help="API key header")
    p_repl.set_defaults(func=_cmd_repl)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
