#!/usr/bin/env python3
"""OpenAI-compatible Apple Silicon MLX server for UnimeType Transliteration (`3.5 zh-en` & `3.0`).

Runs `UnimeType/Transliteration-3.5-zh-{4B,9B}` or `UnimeType/Transliteration-3.0-{0.8B,2B,4B,9B}`
MLX 6-bit checkpoints locally on `127.0.0.1` with greedy decoding (`temp=0.0`) and automatic
`unimetype-convert-short-v3` model aliasing.

Quickstart (with `uv`):
    uv run --with mlx-lm python3 runtimes/mlx/serve_mlx.py --tier zh-9B --port 8080
"""

from __future__ import annotations

import argparse
import json
import threading
import time
import uuid
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

TIER_REPOS: dict[str, str] = {
    "zh-4b": "UnimeType/Transliteration-3.5-zh-4B",
    "3.5-zh-4b": "UnimeType/Transliteration-3.5-zh-4B",
    "zh-9b": "UnimeType/Transliteration-3.5-zh-9B",
    "3.5-zh-9b": "UnimeType/Transliteration-3.5-zh-9B",
    "4b": "UnimeType/Transliteration-3.4-4B",
    "3.4-4b": "UnimeType/Transliteration-3.4-4B",
    "0.8b": "UnimeType/Transliteration-3.0-0.8B",
    "3.0-0.8b": "UnimeType/Transliteration-3.0-0.8B",
    "2b": "UnimeType/Transliteration-3.0-2B",
    "3.0-2b": "UnimeType/Transliteration-3.0-2B",
    "3.0-4b": "UnimeType/Transliteration-3.0-4B",
    "9b": "UnimeType/Transliteration-3.0-9B",
    "3.0-9b": "UnimeType/Transliteration-3.0-9B",
}


def _strip_stop(text: str) -> str:
    for tok in ("<|im_end|>", "<|endoftext|>"):
        idx = text.find(tok)
        if idx != -1:
            text = text[:idx]
    return text.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve UnimeType Transliteration MLX 6-bit on Apple Silicon.")
    parser.add_argument("--tier", default="zh-4B", help="Model tier: zh-4B, zh-9B (Chinese+English), or 0.8B, 2B, 4B, 9B (12-lang)")
    parser.add_argument("--model", default=None, help="Explicit Hugging Face repo ID or local MLX directory")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8080, help="Bind port (default: 8080)")
    args = parser.parse_args()

    try:
        from mlx_lm import generate, load
        from mlx_lm.sample_utils import make_sampler
    except ImportError as exc:
        raise SystemExit(
            "mlx-lm is required on Apple Silicon. Run with:\n"
            "  uv run --with mlx-lm python3 runtimes/mlx/serve_mlx.py"
        ) from exc

    tier_key = args.tier.strip().lower()
    if tier_key == "08b":
        tier_key = "0.8b"
    repo_id = args.model or TIER_REPOS.get(tier_key)
    if not repo_id:
        raise SystemExit(f"Unknown --tier {args.tier!r}; choose zh-4B, zh-9B, 0.8B, 2B, 4B, or 9B, or pass --model.")

    public_model_id = repo_id if "transliteration" in repo_id.lower() else f"UnimeType/Transliteration-3.5-{args.tier}"

    print(f"Loading MLX checkpoint: {repo_id} ...")
    t0 = time.perf_counter()
    model, tokenizer = load(repo_id)
    sampler = make_sampler(temp=0.0)
    infer_lock = threading.Lock()
    print(f"Loaded {public_model_id} in {time.perf_counter() - t0:.2f}s")
    print(f"Listening on http://{args.host}:{args.port}/v1  (model: {public_model_id})")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *log_args: Any) -> None:
            return

        def _send_json(self, status: int, body: dict[str, Any]) -> None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            if self.path in ("/health", "/v1/health"):
                self._send_json(HTTPStatus.OK, {"status": "ok", "model": public_model_id})
                return
            if self.path == "/v1/models":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "object": "list",
                        "data": [
                            {
                                "id": public_model_id,
                                "object": "model",
                                "created": 1763078400,
                                "owned_by": "unimetype",
                            }
                        ],
                    },
                )
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": {"message": f"Unknown path {self.path}"}})

        def do_POST(self) -> None:
            if self.path != "/v1/chat/completions":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": {"message": f"Unknown path {self.path}"}})
                return

            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            try:
                req = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": {"message": f"Invalid JSON: {exc}"}})
                return

            messages = [
                {"role": str(m.get("role", "user")), "content": str(m.get("content", ""))}
                for m in (req.get("messages") or [])
                if isinstance(m, dict) and str(m.get("content", "")).strip()
            ]
            if not messages:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": {"message": "messages must be non-empty"}})
                return

            max_tokens = min(int(req.get("max_tokens") or 256), 512)
            prompt = tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True,
            )

            with infer_lock:
                out = generate(
                    model,
                    tokenizer,
                    prompt=prompt,
                    max_tokens=max_tokens,
                    sampler=sampler,
                    verbose=False,
                )

            cleaned = _strip_stop(out)
            self._send_json(
                HTTPStatus.OK,
                {
                    "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
                    "object": "chat.completion",
                    "created": int(time.time()),
                    "model": public_model_id,
                    "choices": [
                        {
                            "index": 0,
                            "message": {"role": "assistant", "content": cleaned},
                            "finish_reason": "stop",
                        }
                    ],
                },
            )

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
