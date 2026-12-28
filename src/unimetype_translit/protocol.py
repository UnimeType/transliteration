"""Reference implementation of the `unimetype-convert-short-v3` wire protocol."""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Sequence

PROTOCOL_VERSION = "unimetype-convert-short-v3"
NO_ALTERNATIVE_SENTINEL = "UNIMETYPE_NO_ALTERNATIVE"

SHORT_PROTOCOL_LANGUAGES: frozenset[str] = frozenset(
    {
        "arabic",
        "chinese",
        "english",
        "french",
        "german",
        "greek",
        "hindi",
        "italian",
        "japanese",
        "portuguese",
        "russian",
        "spanish",
        "vietnamese",
    }
)

LANGUAGE_ALIASES: dict[str, str] = {
    "ar": "arabic",
    "arabic": "arabic",
    "arabizi": "arabic",
    "zh": "chinese",
    "zh-cn": "chinese",
    "zh-hans": "chinese",
    "chinese": "chinese",
    "pinyin": "chinese",
    "en": "english",
    "english": "english",
    "fr": "french",
    "french": "french",
    "de": "german",
    "german": "german",
    "el": "greek",
    "greek": "greek",
    "greeklish": "greek",
    "hi": "hindi",
    "hindi": "hindi",
    "hinglish": "hindi",
    "it": "italian",
    "italian": "italian",
    "ja": "japanese",
    "jp": "japanese",
    "japanese": "japanese",
    "romaji": "japanese",
    "pt": "portuguese",
    "portuguese": "portuguese",
    "ru": "russian",
    "russian": "russian",
    "es": "spanish",
    "spanish": "spanish",
    "vi": "vietnamese",
    "vietnamese": "vietnamese",
    "telex": "vietnamese",
}

SHORT_PROTOCOL_MODEL_MARKERS: tuple[str, ...] = (
    "transliteration-4.",
    "transliteration-4-",
    "transliteration-v4",
    "transliteration-3.",
    "transliteration-3-",
    "transliteration-v3",
    "transliteration-2.",
    "transliteration-2-",
    "transliteration-v2",
    "transliteration-0.8b",
    "transliteration-2b",
    "transliteration-4b",
    "transliteration-9b",
    "unimetype/transliteration-",
    "unimetype-convert",
    "qwen3.5-0.8b-convert",
    "qwen35-0.8b-convert",
    "qwen3.5-4b-convert",
    "qwen35-4b-convert",
    "qwen3.5-9b",
    "qwen35-9b",
)

_THINK_PREFIX_RE = re.compile(r"^\s*<think>.*?</think>\s*", flags=re.DOTALL)


@dataclass(frozen=True)
class LexiconEntry:
    """Custom contact, brand, or glossary term passed in `lexicon.entries`."""

    preferred: str
    reading: str | None = None
    language: str | None = None
    note: str | None = None

    def to_dict(self) -> dict[str, str]:
        out: dict[str, str] = {"preferred": self.preferred.strip()}
        if self.reading:
            out["reading"] = self.reading.strip()
        if self.language:
            out["language"] = normalize_language(self.language)
        if self.note:
            out["note"] = self.note.strip()
        return out


@dataclass(frozen=True)
class ConversionResult:
    """Result returned by a local `Transliteration` OpenAI-compatible server."""

    output: str
    elapsed_ms: float
    model: str
    wire_message: str
    exhausted: bool = False
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    raw_response: dict[str, Any] = field(default_factory=dict, repr=False)


def normalize_language(lang: str) -> str:
    key = (lang or "").strip().lower()
    if key in LANGUAGE_ALIASES:
        return LANGUAGE_ALIASES[key]
    raise ValueError(
        f"Unsupported language {lang!r}. Supported: "
        f"{', '.join(sorted(SHORT_PROTOCOL_LANGUAGES - {'english'}))}"
    )


def matches_short_protocol_model(model_name: str) -> bool:
    """Return True if UnimeType clients auto-enable `unimetype-convert-short-v3` for `model_name`."""
    lowered = (model_name or "").strip().lower()
    if not lowered:
        return False
    return any(marker in lowered for marker in SHORT_PROTOCOL_MODEL_MARKERS)


def build_short_protocol_message(
    input_text: str,
    *,
    primary_language: str = "chinese",
    enabled_languages: Sequence[str] | None = None,
    operation: str = "convert",
    japanese_output_style: str = "natural",
    context: str | None = None,
    rejected_outputs: Sequence[str] | None = None,
    lexicon: Sequence[LexiconEntry | dict[str, Any]] | dict[str, Any] | None = None,
) -> str:
    """Serialize a canonical single-line `unimetype-convert-short-v3` JSON user message.

    Matches the exact wire format emitted by UnimeType desktop and mobile clients:
    - Zero whitespace JSON separators `( ",", ":" )`
    -Sorted `enabled_languages` always containing `"english"` and `primary_language`
    - `<` escaped as `\\u003c` so raw ChatML tags in code spans never collide with special tokens
    """
    if operation not in ("convert", "reconvert"):
        raise ValueError(f"Invalid operation {operation!r}; expected 'convert' or 'reconvert'.")
    if not input_text or not input_text.strip():
        raise ValueError("input_text must be non-empty.")

    primary = normalize_language(primary_language)
    if primary == "english":
        primary = "chinese"

    enabled_set: set[str] = {"english", primary}
    if enabled_languages:
        for item in enabled_languages:
            enabled_set.add(normalize_language(item))
    enabled_sorted = sorted(enabled_set)

    payload: dict[str, Any] = {
        "operation": operation,
        "input": input_text,
        "enabled_languages": enabled_sorted,
        "primary_language": primary,
    }

    if context:
        payload["context"] = context

    if "japanese" in enabled_set:
        style = (japanese_output_style or "natural").strip().lower()
        if style not in ("natural", "kana"):
            raise ValueError(
                f"Invalid japanese_output_style {japanese_output_style!r}; expected 'natural' or 'kana'."
            )
        payload["japanese_output_style"] = style

    if operation == "reconvert" and rejected_outputs:
        cleaned_rejected = [item for item in rejected_outputs if item]
        if cleaned_rejected:
            payload["rejected_outputs"] = cleaned_rejected

    if lexicon is not None:
        if isinstance(lexicon, dict):
            entries = lexicon.get("entries") or []
        else:
            entries = [
                item.to_dict() if isinstance(item, LexiconEntry) else dict(item)
                for item in lexicon
            ]
        valid_entries = [e for e in entries if isinstance(e, dict) and str(e.get("preferred", "")).strip()]
        if valid_entries:
            payload["lexicon"] = {"entries": valid_entries}

    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def build_raw_chatml_prompt(wire_message: str) -> str:
    """Format the exact non-thinking Qwen3.5 ChatML prompt used by `Transliteration` (`3.5-zh` / `3.0` / `2.0`)."""
    return (
        f"<|im_start|>user\n{wire_message}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )


def clean_model_output(raw_text: str) -> str:
    """Strip optional `<think>...</think>` blocks and trailing ChatML stop markers."""
    text = _THINK_PREFIX_RE.sub("", raw_text or "")
    for tok in ("<|im_end|>", "<|endoftext|>"):
        idx = text.find(tok)
        if idx != -1:
            text = text[:idx]
    return text.strip()


def _resolve_default_api_key(explicit: str | None) -> str:
    if explicit and explicit != "local":
        return explicit
    for env_name in ("UNIMETYPE_API_KEY", "LM_API_TOKEN", "OPENAI_API_KEY"):
        val = os.environ.get(env_name, "").strip()
        if val:
            return val
    return explicit or "local"


def _is_loopback_url(url: str) -> bool:
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    return host in ("127.0.0.1", "localhost", "::1")


class LocalTranslitClient:
    """Zero-dependency OpenAI-compatible client for LM Studio, Ollama, `llama-server`, `mlx-lm`, and vLLM."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:1234/v1",
        model: str | None = None,
        api_key: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        if not self.base_url.endswith("/v1"):
            self.base_url = f"{self.base_url}/v1"
        self.model = model
        self.api_key = _resolve_default_api_key(api_key)
        self.timeout = timeout
        if _is_loopback_url(self.base_url):
            self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        else:
            self._opener = urllib.request.build_opener()

    def list_models(self) -> list[str]:
        req = urllib.request.Request(
            f"{self.base_url}/models",
            headers={"Authorization": f"Bearer {self.api_key}"},
            method="GET",
        )
        with self._opener.open(req, timeout=self.timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        data = body.get("data") or []
        return [str(item["id"]) for item in data if isinstance(item, dict) and "id" in item]

    def resolve_model(self) -> str:
        if self.model:
            return self.model
        models = self.list_models()
        for m in models:
            if matches_short_protocol_model(m):
                self.model = m
                return m
        if len(models) == 1:
            self.model = models[0]
            return models[0]
        raise RuntimeError(
            f"No Transliteration model auto-detected at {self.base_url}/models "
            f"(available: {models}). Pass --model explicitly."
        )

    def convert(
        self,
        input_text: str,
        *,
        primary_language: str = "chinese",
        enabled_languages: Sequence[str] | None = None,
        operation: str = "convert",
        japanese_output_style: str = "natural",
        context: str | None = None,
        rejected_outputs: Sequence[str] | None = None,
        lexicon: Sequence[LexiconEntry | dict[str, Any]] | dict[str, Any] | None = None,
        max_tokens: int = 256,
    ) -> ConversionResult:
        model_id = self.resolve_model()
        wire_msg = build_short_protocol_message(
            input_text,
            primary_language=primary_language,
            enabled_languages=enabled_languages,
            operation=operation,
            japanese_output_style=japanese_output_style,
            context=context,
            rejected_outputs=rejected_outputs,
            lexicon=lexicon,
        )
        req_body = {
            "model": model_id,
            "temperature": 0,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": wire_msg}],
        }
        payload_bytes = json.dumps(req_body, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=payload_bytes,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        t0 = time.perf_counter()
        try:
            with self._opener.open(req, timeout=self.timeout) as resp:
                raw_json = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"HTTP {exc.code} from {self.base_url}/chat/completions: {detail}"
            ) from exc
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        choices = raw_json.get("choices") or []
        content = ""
        if choices and isinstance(choices[0], dict):
            msg = choices[0].get("message") or {}
            content = str(msg.get("content") or "")

        cleaned = clean_model_output(content)
        usage = raw_json.get("usage") or {}
        return ConversionResult(
            output=cleaned,
            elapsed_ms=elapsed_ms,
            model=model_id,
            wire_message=wire_msg,
            exhausted=(cleaned == NO_ALTERNATIVE_SENTINEL),
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            raw_response=raw_json,
        )
