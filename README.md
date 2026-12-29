<p align="center">
  <img src="./assets/hero-editorial.png" alt="UnimeType Transliteration — On-Device IME Engines" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/UnimeType/transliteration/actions"><img src="https://github.com/UnimeType/transliteration/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://huggingface.co/UnimeType"><img src="https://img.shields.io/badge/Hugging%20Face-3.5--zh%20%26%203.4%20Models-1D1D1F?style=flat" alt="Hugging Face Models" /></a>
  <a href="https://huggingface.co/spaces/UnimeType/Transliteration-Playground"><img src="https://img.shields.io/badge/Playground-Live%20GGUF%20%26%20Browser%20WASM-515154?style=flat" alt="Playground" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-6E6E73?style=flat" alt="License: Apache-2.0" /></a>
</p>

<p align="center">
  <b>English</b> · <a href="./README.zh-CN.md">简体中文</a> · <a href="./docs/PROTOCOL.md">Short-v3 Protocol Spec</a> · <a href="./docs/UNIMETYPE_SETUP.md">UnimeType App Setup</a> · <a href="https://unimetype.com/download">Download Keyboard App</a>
</p>

---

# UnimeType Transliteration (`3.5 zh-en` & `3.4`)

Official local inference launchers, `unimetype-convert-short-v3` reference client, Ollama `Modelfile`s, and reproducible smoke evaluation suite for **UnimeType Transliteration** — Apache-2.0 on-device input-method transliteration engines fine-tuned on unquantized BF16 `Qwen/Qwen3.5`:

- **`Transliteration 3.5 zh-en` (`4B` & `9B`)** — Dedicated **Chinese Pinyin + English** bilingual specialists. **`3.5-zh-9B`** reaches **`87.2%` (`231/265`, `0` damaged)** on `product-v2/chinese` (surpassing cloud `DeepSeek V4.1 Flash` at `84.5%`) and **`93.2%`** on `reconvert`; **`3.5-zh-4B`** runs `2×` faster (`P50 197 ms` on M5 Pro) and hits **`85.0%` (`51/60`)** on the blind real-world typing stress suite.
- **`Transliteration 3.4` (`4B`)** — Recommended **12-language / 13-mode** universal IME model covering Chinese, Japanese (`natural` & `kana`), Hindi, Arabic, Russian, Greek, Vietnamese, Spanish, French, Portuguese, German, and Italian. Hits **`74.0%` (`1,436/1,941`, `0 / 2,342` damaged)** with client-side `UMLT` v1 word lattices — beating our previous `3.0-9B` (`59.4%`) by **`+14.6 pp`** in half the RAM. (`3.0-2B` & `3.0-0.8B` remain available for `< 2 GB` / browser WASM.)

**[UnimeType](https://unimetype.com)** gives you **one keyboard for all your languages — no switching keyboards across apps or mid-sentence**. Keep a single clean ASCII keyboard so single-key shortcuts in **Figma, Photoshop, or Blender** never get eaten by an active IME, `\cite{}` commands and half-width math symbols in **Overleaf / LaTeX** stay intact, **WASD / Shift** controls in games never trigger a candidate bar, **WhatsApp / Excel** quotes and **WeChat / LINE** chats never land in the wrong input state, and **Terminal / IDE / Vim** commands run cleanly — then press **Caps Lock / Convert** to convert phonetic drafts in place only when you want native script.

---

## Why Dedicated On-Device IME Weights?

General-purpose chat LLMs require a 2,000–3,500 token system prompt to stop them from answering questions, translating inline English identifiers, or mangling URLs and code spans. On local hardware, pre-filling thousands of system tokens on every conversion adds hundreds of milliseconds of latency.

**UnimeType Transliteration** compiles those conversion and boundary rules directly into the model weights:

- **`0` System-Prompt Tokens (`unimetype-convert-short-v3`)**: Accepts a compact single-line JSON user message with an empty system prompt and `temperature = 0`.
- **Zero-Reasoning First-Token Latency**: Bakes `<|im_start|>assistant\n<think>\n\n</think>\n\n` directly into `chat_template.jinja` across MLX, Safetensors, and GGUF so converted text starts on token #1.
- **Strict Protected-Span & Pangu Spacing Preservation (`0` Damaged Variants)**: Leaves inline English terms, `@handles`, `#issue` numbers, URLs, hex colors (`#FAF9F5`), file paths, CLI flags, Markdown numbered lists (`1. ...`), and LaTeX commands (`\cite{...}`) intact.
- **Typo Repair, Personal `lexicon`, & Multi-Word `reconvert`**: Recovers adjacent-key transpositions and fuzzy Pinyin (`n/ng`, `z/zh`), honors user glossary terms without false-positive hijacking, and emits `UNIMETYPE_NO_ALTERNATIVE` when closed-set `reconvert` candidates are exhausted.

---

## Official Open-Weight Checkpoints (Apache-2.0)

All repositories on Hugging Face ship with immutable Git tags and SHA-256 manifests (`PROVENANCE.json` & `SHA256SUMS`):

### 1. Chinese + English Specialists — `Transliteration 3.5 zh-en` *(Latest · `v3.5-zh`)*

| Tier & Highlights | Apple Silicon (`MLX 6-bit`) | PyTorch / vLLM (`BF16 Safetensors`) | `llama.cpp` / Ollama / LM Studio (`GGUF`) |
| --- | --- | --- | --- |
| **`3.5-zh-9B`** · Flagship (`~5.7–7.3 GB`, `P50 401 ms`, **`87.2%` `pv2-zh` beats cloud DeepSeek**, `93.2%` reconvert) | [`Transliteration-3.5-zh-9B`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-9B) | [`9B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-9B-Safetensors) | [`9B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-9B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`3.5-zh-4B`** · Ultra-fast (`~2.7–3.4 GB`, **`P50 197 ms`**, **`85.0%` blind stress60**, `7/15` dogfood traces) | [`Transliteration-3.5-zh-4B`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-4B) | [`4B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-4B-Safetensors) | [`4B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-4B-GGUF) (`Q4_K_M` · `Q8_0`) |

### 2. 12-Language Universal — `Transliteration 3.4` *(Recommended)* & `3.0` Ultra-Light

| Tier & Hardware Target | Apple Silicon (`MLX 6-bit`) | PyTorch / vLLM (`BF16 Safetensors`) | `llama.cpp` / Ollama / LM Studio (`GGUF`) |
| --- | --- | --- | --- |
| **`3.4-4B`** · **Recommended 12-language default** (`~2.7–3.4 GB`, **`74.0%` beats `3.0-9B` by `+14.6 pp`**, `0` damaged) | [`Transliteration-3.4-4B`](https://huggingface.co/UnimeType/Transliteration-3.4-4B) | [`4B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.4-4B-Safetensors) | [`4B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.4-4B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`3.0-2B`** · Compact laptop IME (`~1.4–2.1 GB`) | [`Transliteration-3.0-2B`](https://huggingface.co/UnimeType/Transliteration-3.0-2B) | [`2B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.0-2B-Safetensors) | [`2B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.0-2B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`3.0-0.8B`** · Ultra-light laptops & browser WASM (`~0.6–0.8 GB`) | [`Transliteration-3.0-0.8B`](https://huggingface.co/UnimeType/Transliteration-3.0-0.8B) | [`0.8B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.0-0.8B-Safetensors) | [`0.8B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.0-0.8B-GGUF) (`Q4_K_M` · `Q8_0`) |

<details>
<summary>Previous / superseded releases (kept public on Hugging Face for backwards compatibility)</summary>

- **Superseded 12-language `v3.0` (`4B`, `9B`)** — replaced by `Transliteration-3.4-4B`: [`3.0-4B`](https://huggingface.co/UnimeType/Transliteration-3.0-4B) · [`3.0-9B`](https://huggingface.co/UnimeType/Transliteration-3.0-9B)
- **Legacy `v2.0` (`0.8B`, `4B`, `9B`)**: [`2.0-0.8B`](https://huggingface.co/UnimeType/Transliteration-2.0-0.8B) · [`2.0-4B`](https://huggingface.co/UnimeType/Transliteration-2.0-4B) · [`2.0-9B`](https://huggingface.co/UnimeType/Transliteration-2.0-9B)
- **Legacy `v1.0` (`4B`)**: [`Transliteration-4B`](https://huggingface.co/UnimeType/Transliteration-4B)

</details>

Try in browser without installing anything: **[UnimeType/Transliteration-Playground](https://huggingface.co/spaces/UnimeType/Transliteration-Playground)**.

---

## One-Command Local Quickstart

Clone this repository first:

```bash
git clone https://github.com/UnimeType/transliteration.git
cd transliteration
```

Every launcher below registers a model identifier containing `transliteration-3.`, so the **[UnimeType Keyboard App](https://unimetype.com/download)** automatically enables the zero-prompt `unimetype-convert-short-v3` protocol (with syllable `seg` and `v4` Chinese word-lattice hints).

### 1. Ollama (`macOS` · `Windows` · `Linux`)

```bash
./runtimes/ollama/register_ollama.sh zh-9b  # Chinese+English flagship (or zh-4b)
./runtimes/ollama/register_ollama.sh 4b     # Recommended 12-language (3.4-4b; or 2b / 0.8b)
```

- **OpenAI Base URL**: `http://127.0.0.1:11434/v1`
- **Model ID**: `transliteration-3.5-zh-9b` / `transliteration-3.5-zh-4b` / `transliteration-3.4-4b`

### 2. LM Studio (`MLX 6-bit` on Apple Silicon · `GGUF` on Windows/Linux)

```bash
./runtimes/lmstudio/setup_lms.sh zh-9B      # Chinese+English flagship (or zh-4B)
./runtimes/lmstudio/setup_lms.sh 4B         # Recommended 12-language (3.4-4B; or 2B / 0.8B)
```

- **OpenAI Base URL**: `http://127.0.0.1:1234/v1`
- **Model ID**: `transliteration-3.5-zh-9b-mlx` *(Apple Silicon)* or `transliteration-3.5-zh-9b` *(GGUF)*

### 3. Native Apple Silicon `mlx-lm` Server (Lightweight Zero-GUI Daemon)

```bash
uv run --with mlx-lm python3 runtimes/mlx/serve_mlx.py --tier zh-9B --port 8080
```

- **OpenAI Base URL**: `http://127.0.0.1:8080/v1`
- **Model ID**: `UnimeType/Transliteration-3.5-zh-9B`

### 4. `llama.cpp` (`llama-server` with `--reasoning off`)

```bash
./runtimes/llamacpp/serve_llamacpp.sh zh-4B Q4_K_M 8080
```

- **OpenAI Base URL**: `http://127.0.0.1:8080/v1`
- **Model ID**: `unimetype/transliteration-3.5-zh-4b`

---

## CLI, Interactive REPL, & SDK Usage (Zero External Dependencies)

The reference Python package in `src/unimetype_translit` uses only the Python standard library (`>= 3.10`) and automatically bypasses system HTTP proxies for `127.0.0.1` / `localhost`.

```bash
pip install -e .

# 1. Inspect running local servers & verify short-v3 model-name detection
PYTHONPATH=src python3 -m unimetype_translit.cli doctor

# 2. Convert bilingual romanized input from terminal
PYTHONPATH=src python3 -m unimetype_translit.cli convert \
  "gang zai Figma li tiaohao navigation bar de auto layout, ni an V qie hui move tool kan xia" \
  -l zh -v

# 3. Interactive terminal REPL (`/r` cycles homophone reconversions)
PYTHONPATH=src python3 -m unimetype_translit.cli repl -l zh
```

### Wire Protocol Example (`curl`)

```bash
curl --noproxy '*' http://127.0.0.1:1234/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "transliteration-3.5-zh-4b-mlx",
    "temperature": 0,
    "max_tokens": 256,
    "messages": [
      {
        "role": "user",
        "content": "{\"operation\":\"convert\",\"input\":\"wo zai Overleaf li ba Table 3 de ablation jieguo bu shang le, shunbian jia le \\\\cite{vaswani2017}\",\"enabled_languages\":[\"chinese\",\"english\"],\"primary_language\":\"chinese\"}"
      }
    ]
  }'
```

See **[`docs/PROTOCOL.md`](./docs/PROTOCOL.md)** for the full `unimetype-convert-short-v3` JSON specification and **[`examples/`](./examples/)** for standalone Python and Node.js 20+ scripts.

---

## Verified Benchmarks

### 1. Chinese + English 6-Suite Benchmark (`Transliteration 3.5 zh-en` vs. `3.0` & Cloud)

Evaluated deterministically (`temperature = 0`, `0` system-prompt tokens, Apple M5 Pro `MLX 6-bit`, `0.00%` train/eval overlap):

| Model | P50 Latency | `product-v2/zh` (`/265`) | `pv2 real` (`/55`) | Damaged | `blind_268` Exact / Loose | `reconvert` (`/59`) | `lexicon` (`/13`) | `zh_real_stress_60` | `jianpin_72` | `trace_15` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Kimi K3.1 Pro** *(Cloud)* | `555 ms` | **92.8%** (`246`) | **39/55** | 0 | **97.0%** (`260`) / — | — | — | — | **91.7%** (`66`) | 2/15 |
| **DeepSeek V4.1 Flash** *(Cloud)* | `399 ms` | 84.5% (`224`) | 31/55 | 0 | — | — | — | — | 72.2% (`52`) | — |
| `Transliteration-3.0-4B` *(12-lang)* | `255 ms` | 67.5% (`179`) | — | 0 | 81.0% / 87.7% | — | — | 70.0% (`42`) | 30.6% (`22`) | 4/15 |
| `Transliteration-3.0-9B` *(12-lang)* | `388 ms` | 71.7% (`190`) | 27/55 | 0 | 83.2% / 89.6% | — | — | — | 33.3% (`24`) | 1/15 |
| **`Transliteration-3.5-zh-4B`** | **`197 ms`** | 82.3% (`218`) | 30/55 | **0** | 86.2% / 87.7% | 84.7% (`50`) | 84.6% (`11`) | **85.0%** (`51`) | 58.3% (`42`) | **7/15** |
| **`Transliteration-3.5-zh-9B`** | `401 ms` | **87.2%** (`231`) | **38/55** | **0** | **89.2% / 89.9%** | **93.2%** (`55`) | **92.3%** (`12`) | 76.7% (`46`) | 55.6% (`40`) | 3/15 |

### 2. Local 60-Case Smoke Eval (`eval/smoke_60.jsonl`)

Run the included 12-language 60-case benchmark directly against your local runtime:

```bash
python3 eval/eval_local.py --base-url http://127.0.0.1:1234/v1 --model transliteration-3.5-zh-4b-mlx
```

---

## License

Apache License 2.0 — see [`LICENSE`](./LICENSE).
