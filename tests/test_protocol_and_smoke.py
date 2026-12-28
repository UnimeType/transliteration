from __future__ import annotations

import json
import unittest
from pathlib import Path

from unimetype_translit import (
    NO_ALTERNATIVE_SENTINEL,
    LexiconEntry,
    build_raw_chatml_prompt,
    build_short_protocol_message,
    clean_model_output,
    matches_short_protocol_model,
    normalize_language,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


class ProtocolContractTests(unittest.TestCase):
    def test_short_protocol_message_canonical_json_and_lt_escape(self) -> None:
        wire = build_short_protocol_message(
            "check <div class='hdr'> in Figma",
            primary_language="zh",
        )
        self.assertNotIn("<div", wire)
        self.assertIn("\\u003cdiv", wire)
        parsed = json.loads(wire)
        self.assertEqual(parsed["operation"], "convert")
        self.assertEqual(parsed["primary_language"], "chinese")
        self.assertEqual(parsed["enabled_languages"], ["chinese", "english"])

    def test_japanese_mode_and_reconvert_fields(self) -> None:
        wire = build_short_protocol_message(
            "kankou",
            primary_language="ja",
            operation="reconvert",
            japanese_output_style="natural",
            rejected_outputs=["観光"],
            lexicon=[LexiconEntry(preferred="阪本", reading="sakamoto", language="ja")],
        )
        parsed = json.loads(wire)
        self.assertEqual(parsed["operation"], "reconvert")
        self.assertEqual(parsed["japanese_output_style"], "natural")
        self.assertEqual(parsed["rejected_outputs"], ["観光"])
        self.assertEqual(parsed["lexicon"]["entries"][0]["preferred"], "阪本")

    def test_model_auto_detection_matches_unimetype_clients(self) -> None:
        for valid_id in (
            "transliteration-3.5-zh-4b",
            "transliteration-3.5-zh-9b",
            "transliteration-3.5-zh-4b-mlx",
            "transliteration-3.5-zh-9b-mlx",
            "UnimeType/Transliteration-3.5-zh-9B-GGUF",
            "transliteration-3.0-0.8b",
            "transliteration-3.0-2b",
            "transliteration-3.0-4b",
            "transliteration-3.0-9b",
            "transliteration-2.0-0.8b",
            "transliteration-2.0-4b",
            "transliteration-2.0-9b",
            "UnimeType/Transliteration-2.0-4B",
            "UnimeType/Transliteration-2.0-9B-GGUF",
            "Transliteration-2.0-0.8B-Convert-Q4_K_M.gguf",
            "unimetype/transliteration-2.6-4b-mlx-6bit",
        ):
            self.assertTrue(matches_short_protocol_model(valid_id), valid_id)

        for non_short_id in ("gpt-5.4", "deepseek-chat", "qwen3-8b-instruct"):
            self.assertFalse(matches_short_protocol_model(non_short_id), non_short_id)

    def test_clean_model_output_and_chatml_prompt(self) -> None:
        raw = "<think>\n\n</think>\n\n请看下 Figma 稿<|im_end|>trailing"
        self.assertEqual(clean_model_output(raw), "请看下 Figma 稿")
        self.assertEqual(clean_model_output(NO_ALTERNATIVE_SENTINEL), NO_ALTERNATIVE_SENTINEL)

        prompt = build_raw_chatml_prompt('{"operation":"convert","input":"nihao"}')
        self.assertTrue(prompt.endswith("<|im_start|>assistant\n<think>\n\n</think>\n\n"))

    def test_smoke_60_dataset_integrity(self) -> None:
        path = REPO_ROOT / "eval" / "smoke_60.jsonl"
        lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        self.assertEqual(len(lines), 60)

        seen_ids: set[str] = set()
        seen_langs: set[str] = set()
        saw_ja_kana = False

        for raw in lines:
            self.assertNotIn("[[", raw)
            item = json.loads(raw)
            cid = item["id"]
            self.assertNotIn(cid, seen_ids)
            seen_ids.add(cid)

            lang = normalize_language(item["primary_language"])
            seen_langs.add(lang)
            if lang == "japanese" and item.get("japanese_output_style") == "kana":
                saw_ja_kana = True

            self.assertTrue(isinstance(item["accepted_outputs"], list) and len(item["accepted_outputs"]) >= 1)
            if item.get("operation") == "reconvert":
                self.assertTrue(
                    isinstance(item.get("rejected_outputs"), list) and len(item["rejected_outputs"]) >= 1,
                    f"reconvert case {cid} must declare rejected_outputs",
                )

        expected_12 = {
            "chinese",
            "japanese",
            "hindi",
            "arabic",
            "russian",
            "greek",
            "vietnamese",
            "spanish",
            "french",
            "portuguese",
            "german",
            "italian",
        }
        self.assertEqual(seen_langs, expected_12)
        self.assertTrue(saw_ja_kana)


if __name__ == "__main__":
    unittest.main()
