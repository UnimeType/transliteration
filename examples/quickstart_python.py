#!/usr/bin/env python3
"""Minimal zero-dependency Python example for UnimeType Transliteration 2.0 (`v2.6`)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from unimetype_translit import LexiconEntry, LocalTranslitClient  # noqa: E402


def main() -> None:
    # Auto-connects to LM Studio (:1234), or pass base_url="http://127.0.0.1:11434/v1" for Ollama
    client = LocalTranslitClient(base_url="http://127.0.0.1:1234/v1")

    # 1. Cross-app bilingual conversion (Chinese Pinyin + Figma UI terms)
    res = client.convert(
        "gang zai Figma li tiaohao navigation bar de auto layout, daochu 2x SVG gei @linlin",
        primary_language="chinese",
    )
    print(f"[Convert · {res.elapsed_ms:.0f} ms] {res.output}")

    # 2. Custom contact/glossary disambiguation via `lexicon`
    res_lex = client.convert(
        "qing ba zhe fen hetong fa gei luyao queren qianzhang",
        primary_language="chinese",
        lexicon=[LexiconEntry(preferred="陆遥", reading="luyao", language="chinese")],
    )
    print(f"[Lexicon · {res_lex.elapsed_ms:.0f} ms] {res_lex.output}")

    # 3. Homophone `reconvert` cycling until `UNIMETYPE_NO_ALTERNATIVE`
    seen: list[str] = ["其中"]
    alt = client.convert(
        "qizhong",
        primary_language="chinese",
        operation="reconvert",
        rejected_outputs=seen,
    )
    print(f"[Reconvert · {alt.elapsed_ms:.0f} ms] {alt.output} (exhausted={alt.exhausted})")


if __name__ == "__main__":
    main()
