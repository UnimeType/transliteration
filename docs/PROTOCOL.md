# `unimetype-convert-short-v3` Wire Protocol Specification

`unimetype-convert-short-v3` is the zero-system-prompt JSON wire contract used by **UnimeType Transliteration 2.0 (`v2.6`)** (`0.8B`, `4B`, and `9B`).

Traditional general-purpose LLMs require a 2,000–3,000 token system prompt to avoid chatting back, translating English technical identifiers, or breaking protected spans (`@handles`, URLs, CLI flags, LaTeX commands). In `Transliteration-2.0`, those behavioral rules are distilled directly into the weights via supervised fine-tuning and preference alignment, eliminating system-prompt prefill latency on consumer CPUs, GPUs, and Apple Silicon NPUs/GPUs.

---

## 1. OpenAI-Compatible Request Envelope

Send a single `user` message with **`temperature: 0`** and **no `system` message** (or an empty `system` message, which compliant templates omit):

```json
{
  "model": "UnimeType/Transliteration-2.0-4B",
  "temperature": 0,
  "max_tokens": 256,
  "messages": [
    {
      "role": "user",
      "content": "{\"operation\":\"convert\",\"input\":\"gang zai Figma li tiaohao auto layout\",\"enabled_languages\":[\"chinese\",\"english\"],\"primary_language\":\"chinese\"}"
    }
  ]
}
```

### Non-Thinking ChatML Prompt Contract

All official `v2.6` checkpoints (`MLX 6-bit`, `BF16 Safetensors`, and `GGUF`) bake an unconditional empty `<think>` block into `chat_template.jinja` so Qwen3.5 emits converted text on the very first generated token:

```text
<|im_start|>user
{"operation":"convert","input":"...","enabled_languages":["chinese","english"],"primary_language":"chinese"}<|im_end|>
<|im_start|>assistant
<think>

</think>

```

- **Stop tokens**: `<|im_end|>` (`248046`) and `<|endoftext|>` (`248044`).
- If you run `llama-server` (`llama.cpp`), pass `--reasoning off`.
- If you run Ollama, use the official Modelfiles in [`runtimes/ollama/`](../runtimes/ollama/) so the exact non-thinking template and stop tokens are registered automatically.

---

## 2. `user` JSON Payload Schema

The `content` of the `user` message MUST be a **single-line compact JSON string** serialized without spaces after separators (`separators=(",", ":")`) and with `<` escaped as `\u003c`.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `operation` | `"convert" \| "reconvert"` | Yes | `"convert"` for initial conversion; `"reconvert"` to request an alternative homophone/candidate not in `rejected_outputs`. |
| `input` | `string` | Yes | Raw romanized, ASCII, or mixed-script text (`1–600` chars recommended). |
| `enabled_languages` | `string[]` | Yes | Sorted deduplicated array of active language names; always includes `"english"` and `primary_language`. |
| `primary_language` | `string` | Yes | Target native script when input is ambiguous across scripts. |
| `japanese_output_style` | `"natural" \| "kana"` | When `"japanese"` is enabled | `"natural"` outputs standard Kanji + Kana (`新幹線`); `"kana"` outputs Hiragana/Katakana without Kanji (`しんかんせん`). |
| `context` | `string` | Optional | Preceding text before the active cursor/selection for disambiguation. |
| `rejected_outputs` | `string[]` | For `"reconvert"` | Ordered list of previously shown candidates that the model must not repeat. |
| `lexicon` | `{"entries": LexiconEntry[]}` | Optional | Dynamic user glossary / contact / brand terms (`{"preferred": "陆遥", "reading": "luyao", "language": "chinese"}`). |

### Supported Languages (12 Languages / 13 Output Modes)

| Canonical Name | ISO Alias | Input Romanization / Convention | Target Script |
| --- | --- | --- | --- |
| `chinese` | `zh` | Toneless Pinyin + inline English | Simplified Chinese (`汉字`) |
| `japanese` (`natural`) | `ja` | Hepburn / Kunrei Romaji + inline English | Kanji + Kana (`漢字かな交じり`) |
| `japanese` (`kana`) | `ja` | Hepburn / Kunrei Romaji + inline English | Kana-only (`かな`) |
| `hindi` | `hi` | Hinglish (Roman Hindi + English) | Devanagari (`देवनागरी`) |
| `arabic` | `ar` | Arabizi (`2/3/5/7/8/9` numerals + Latin) | Arabic (`العربية`) |
| `russian` | `ru` | Latin Russian translit + English | Cyrillic (`Кириллица`) |
| `greek` | `el` | Greeklish (ASCII Greek + English) | Greek (`Ελληνικά`) |
| `vietnamese` | `vi` | Toneless ASCII Vietnamese / Telex + English | Vietnamese (`Tiếng Việt`) |
| `spanish` | `es` | ASCII Spanish (`n -> ñ`, accents) + English | Spanish (`Español`) |
| `french` | `fr` | ASCII French (accents, cedilla, elisions) + English | French (`Français`) |
| `portuguese` | `pt` | ASCII Portuguese (`cao -> ção`, accents) + English | Portuguese (`Português`) |
| `german` | `de` | ASCII German (`ae/oe/ue -> ä/ö/ü`, `ss -> ß`) + English | German (`Deutsch`) |
| `italian` | `it` | ASCII Italian (grave/acute accents) + English | Italian (`Italiano`) |

---

## 3. Output Semantics & Closed-Set Stopping

1. **Direct Text Replacement**: On `"convert"`, the assistant message body is the exact converted string—no JSON wrapper, no markdown fences, and no conversational commentary.
2. **Protected Spans**: Inline English technical terms, URLs, file paths, CLI flags (`--reasoning off`), hex colors (`#FAF9F5`), `@handles`, `#issue` references, and LaTeX commands (`\cite{...}`) are preserved verbatim.
3. **Closed-Set `reconvert` Stopping (`UNIMETYPE_NO_ALTERNATIVE`)**: When `operation` is `"reconvert"` and no plausible alternative spelling or homophone exists beyond `rejected_outputs` (for example, Spanish `cancion` after `["canción"]`), `v2.6` emits the exact sentinel string:
   ```text
   UNIMETYPE_NO_ALTERNATIVE
   ```
   Clients MUST treat `UNIMETYPE_NO_ALTERNATIVE` as end-of-cycle rather than inserting the literal sentinel into the editor.

---

## 4. Automatic Detection in UnimeType Clients

UnimeType desktop (`macOS`, `Windows`, `Linux`) and mobile/web clients automatically switch from the cloud system prompt to `unimetype-convert-short-v3` (`system = ""`) when **AI Service** is set to **Your own API key (`custom_key`)** and the configured model ID contains any of these case-insensitive substrings:

- `transliteration-2.` (e.g., `transliteration-2.0-4b`, `UnimeType/Transliteration-2.0-9B`)
- `transliteration-0.8b`, `transliteration-4b`, `transliteration-9b`
- `unimetype/transliteration-`
- `unimetype-convert`

Run `unimetype-translit doctor` to verify both local connectivity and model-ID auto-detection before testing in the keyboard app.
