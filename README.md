<p align="center">
  <img src="./assets/hero-editorial.png" alt="UnimeType Transliteration 2.0 — 12-Language On-Device IME Engine" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/UnimeType/transliteration/actions"><img src="https://github.com/UnimeType/transliteration/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://huggingface.co/UnimeType"><img src="https://img.shields.io/badge/Hugging%20Face-9%20Checkpoints%20(v2.6)-1D1D1F?style=flat" alt="Hugging Face Models" /></a>
  <a href="https://huggingface.co/spaces/UnimeType/Transliteration-Playground"><img src="https://img.shields.io/badge/Playground-Browser%20WASM%20%26%20Live%20Demo-515154?style=flat" alt="Playground" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-6E6E73?style=flat" alt="License: Apache-2.0" /></a>
</p>

<p align="center">
  <b>English</b> · <a href="./README.zh-CN.md">简体中文</a> · <a href="./docs/PROTOCOL.md">Short-v3 Protocol Spec</a> · <a href="./docs/UNIMETYPE_SETUP.md">UnimeType App Setup</a> · <a href="https://unimetype.com/download">Download Keyboard App</a>
</p>

---

# UnimeType Transliteration 2.0 (`v2.6`)

Official local inference launchers, `unimetype-convert-short-v3` reference client, Ollama `Modelfile`s, and reproducible smoke evaluation suite for **UnimeType Transliteration 2.0** (`0.8B`, `4B`, and `9B`) — Apache-2.0 on-device input-method transliteration engines fine-tuned on `Qwen/Qwen3.5`.

**[UnimeType](https://unimetype.com)** gives you **one keyboard for all your languages — no switching keyboards across apps or mid-sentence**. Keep a single clean ASCII keyboard so single-key shortcuts in **Figma, Photoshop, or Blender** never get eaten by an active IME, `\cite{}` commands and half-width math symbols in **Overleaf / LaTeX** stay intact, **WASD / Shift** controls in games never trigger a candidate bar, **WhatsApp / Excel** quotes and **WeChat / LINE** chats never land in the wrong input state, and **Terminal / IDE / Vim** commands run cleanly — then press **Caps Lock / Convert** to convert romanized text in place only when you want native script.

---

## Why Dedicated On-Device IME Weights?

General-purpose chat LLMs require a 2,000–3,000 token system prompt to stop them from answering questions, translating inline English identifiers, or mangling URLs and code spans. On local hardware, pre-filling thousands of system tokens on every keystroke adds hundreds of milliseconds of latency.

**Transliteration 2.0 (`v2.6`)** compiles those conversion and boundary rules directly into the model weights:

- **`0` System-Prompt Tokens (`unimetype-convert-short-v3`)**: Accepts a compact single-line JSON user message with an empty system prompt and `temperature = 0`.
- **Zero-Reasoning First-Token Latency**: Bakes `<|im_start|>assistant\n<think>\n\n</think>\n\n` directly into `chat_template.jinja` across MLX, Safetensors, and GGUF so converted text starts on token #1.
- **12 Languages / 13 Output Modes**: **Chinese** (Pinyin), **Japanese** (Romaji → Kanji-Kana `natural` & `kana`-only), **Hindi** (Hinglish), **Arabic** (Arabizi), **Russian**, **Greek** (Greeklish), **Vietnamese** (Telex / toneless ASCII), **Spanish**, **French**, **Portuguese**, **German**, and **Italian** — always paired naturally with inline **English**.
- **Strict Protected-Span Preservation**: Leaves inline English product/UI terms, `@handles`, `#issue` numbers, URLs, hex colors (`#FAF9F5`), file paths, CLI flags, and LaTeX commands (`\cite{...}`) untouched.
- **Blind-Typing Typo Repair, Dynamic `lexicon`, & Closed-Set `reconvert`**: Recovers adjacent-key transpositions (`shujuuk` → `数据库`, `yanchanghiu` → `演唱会`, `yanuhuo` → `验货`), honors user glossary terms without false-positive homophone hijacking, and emits `UNIMETYPE_NO_ALTERNATIVE` when closed-set `reconvert` candidates are exhausted.

---

## Official `v2.6` Open-Weight Checkpoints (Apache-2.0)

All 9 official repositories are published on Hugging Face with immutable `v2.6` Git tags and SHA-256 manifests (`PROVENANCE.json` & `SHA256SUMS`):

| Tier & Hardware Target | Apple Silicon (`MLX 6-bit`) | PyTorch / vLLM (`BF16 Safetensors`) | `llama.cpp` / Ollama / LM Studio (`GGUF`) |
| --- | --- | --- | --- |
| **`0.8B`** · Ultra-light laptops, mobile & browser WASM (`~0.6 GB`) | [`Transliteration-2.0-0.8B`](https://huggingface.co/UnimeType/Transliteration-2.0-0.8B) | [`0.8B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-2.0-0.8B-Safetensors) | [`0.8B-GGUF`](https://huggingface.co/UnimeType/Transliteration-2.0-0.8B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`4B`** · Recommended everyday desktop IME (`~2.6–3.2 GB`) | [`Transliteration-2.0-4B`](https://huggingface.co/UnimeType/Transliteration-2.0-4B) | [`4B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-2.0-4B-Safetensors) | [`4B-GGUF`](https://huggingface.co/UnimeType/Transliteration-2.0-4B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`9B`** · Flagship local accuracy (`~5.7–6.8 GB`, beats cloud on Core-5) | [`Transliteration-2.0-9B`](https://huggingface.co/UnimeType/Transliteration-2.0-9B) | [`9B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-2.0-9B-Safetensors) | [`9B-GGUF`](https://huggingface.co/UnimeType/Transliteration-2.0-9B-GGUF) (`Q4_K_M` · `Q8_0`) |

Try in browser without installing anything: **[UnimeType/Transliteration-Playground](https://huggingface.co/spaces/UnimeType/Transliteration-Playground)**.

---

## One-Command Local Quickstart

Clone this repository first:

```bash
git clone https://github.com/UnimeType/transliteration.git
cd transliteration
```

Every launcher below registers a model identifier containing `transliteration-2.0`, so the **[UnimeType Keyboard App](https://unimetype.com/download)** automatically enables the zero-prompt `unimetype-convert-short-v3` protocol when connected.

### 1. Ollama (`macOS` · `Windows` · `Linux`)

Pulls `Q4_K_M` directly from Hugging Face and applies the official non-thinking ChatML `TEMPLATE` and stop tokens:

```bash
./runtimes/ollama/register_ollama.sh 4b   # or 0.8b / 9b
```

- **OpenAI Base URL**: `http://127.0.0.1:11434/v1`
- **Model ID**: `transliteration-2.0-4b`

### 2. LM Studio (`MLX 6-bit` on Apple Silicon · `GGUF` on Windows/Linux)

Automatically detects Apple Silicon (`arm64`) to pull the native `MLX 6-bit` checkpoint, or `GGUF` on x86_64/Linux/Windows:

```bash
./runtimes/lmstudio/setup_lms.sh 4B       # or 0.8B / 9B
```

- **OpenAI Base URL**: `http://127.0.0.1:1234/v1`
- **Model ID**: `unimetype/transliteration-2.0-4b`

### 3. Native Apple Silicon `mlx-lm` Server (Lightweight Zero-GUI Daemon)

```bash
uv run --with mlx-lm python3 runtimes/mlx/serve_mlx.py --tier 4B --port 8080
```

- **OpenAI Base URL**: `http://127.0.0.1:8080/v1`
- **Model ID**: `UnimeType/Transliteration-2.0-4B`

### 4. `llama.cpp` (`llama-server` with `--reasoning off`)

```bash
./runtimes/llamacpp/serve_llamacpp.sh 4B Q4_K_M 8080
```

- **OpenAI Base URL**: `http://127.0.0.1:8080/v1`
- **Model ID**: `unimetype/transliteration-2.0-4b`

---

## CLI, Interactive REPL, & SDK Usage (Zero External Dependencies)

The reference Python package in `src/unimetype_translit` uses only the Python standard library (`>= 3.10`) and automatically bypasses system HTTP proxies for `127.0.0.1` / `localhost`.

```bash
# Optional editable install (exposes `unimetype-translit` command)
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
curl --noproxy '*' http://127.0.0.1:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "transliteration-2.0-4b",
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

See **[`docs/PROTOCOL.md`](./docs/PROTOCOL.md)** for the full `unimetype-convert-short-v3` JSON specification (`japanese_output_style`, `rejected_outputs`, `lexicon`, `<` `\u003c` escaping, and `UNIMETYPE_NO_ALTERNATIVE`), and **[`examples/`](./examples/)** for standalone Python and Node.js 20+ scripts.

---

## Evaluation & Local Smoke Benchmark

### 1. Held-Out Multi-Suite Evaluation (`v2.6` Offline vs. Cloud Baseline)

All `v2.6` local models run with **`0` system-prompt tokens** (`temperature = 0`), compared head-to-head against UnimeType's cloud baseline (`DeepSeek V4.1 Flash` paired with its ~2,800-token production system prompt). Zero sentence or OOD probe overlap (`0.00%`) exists between training data and any evaluation suite:

| Model / Tier | System Prompt | `708` Shared Suite | `Core-5` (`773` Cases) | 12-Language / 13-Mode (`1,573` Cases) | `Dogfood-30` Real Pain Points | `OOD-Unseen-20` Typo Probe Repair |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **`DeepSeek V4.1 Flash` (Cloud)** | ~2,800 tok | 90.82% | 90.30% | **93.20%** | **76.7%** | **90.0%** (18/20) |
| **`Transliteration-2.0-0.8B` (`v2.6`)** | **0 tok** | 72.32% | 71.15% | 69.99% | 36.7% | 45.0% (9/20) |
| **`Transliteration-2.0-4B` (`v2.6`)** | **0 tok** | 89.12% | 87.45% | 88.11% | 56.7% | 75.0% (15/20) |
| **`Transliteration-2.0-9B` (`v2.6`)** | **0 tok** | **92.09%** (`+1.27 pp`) | **90.94%** (`+0.64 pp`) | 91.54% | **76.7%** (`= cloud`) | **90.0%** (18/20, `= cloud`) |

### 2. Run the Included 60-Case Real-World Smoke Suite on Your Own Hardware

[`eval/smoke_60.jsonl`](./eval/smoke_60.jsonl) contains **60 hand-authored `1 native language + English` scenarios** spanning **Design (`Figma / Blender / Photoshop`)**, **Academic Research (`Overleaf / LaTeX / arXiv`)**, **Cross-Border Operations (`WhatsApp / Excel SKU / FOB`)**, **Everyday Messaging**, **Engineering Boundaries**, **Adjacent-Key Typo Repair**, **Dynamic `lexicon`**, and **`reconvert` Homophone Cycling** across all 12 languages / 13 modes:

```bash
python3 eval/eval_local.py --base-url http://127.0.0.1:11434/v1 --model transliteration-2.0-4b
```

Reference Apple Silicon (`mlx-lm`) measurements on `eval/smoke_60.jsonl`:

| Local Checkpoint | Normalized Accuracy | Protected-Span Preservation (`99` Spans) | P50 Latency | P95 Latency |
| --- | ---: | ---: | ---: | ---: |
| **`Transliteration-2.0-0.8B`** (`MLX 6-bit`) | 40.0% | 97.0% (`96/99`) | **98 ms** | 145 ms |
| **`Transliteration-2.0-4B`** (`MLX 6-bit`) | 75.0% | **100.0%** (`99/99`) | **376 ms** | 533 ms |
| **`Transliteration-2.0-9B`** (`MLX 4-bit`) | **78.3%** | **100.0%** (`99/99`) | **722 ms** | 1,046 ms |

---

## Repository Layout

```text
transliteration/
├── docs/
│   ├── PROTOCOL.md              # Formal `unimetype-convert-short-v3` wire specification
│   └── UNIMETYPE_SETUP.md       # Step-by-step UnimeType desktop BYOK / local setup guide
├── eval/
│   ├── smoke_60.jsonl           # 60 real-world bilingual blind-typing test cases (12 languages / 13 modes)
│   └── eval_local.py            # Self-contained accuracy, span-safety, & P50/P95 latency runner
├── examples/
│   ├── quickstart_python.py     # Zero-dependency Python example (convert, lexicon, reconvert)
│   └── quickstart_node.mjs      # Zero-dependency Node.js 20+ fetch example
├── runtimes/
│   ├── llamacpp/                # `llama-server` launcher (`--reasoning off`)
│   ├── lmstudio/                # `lms` CLI setup (auto-picks MLX on Apple Silicon, GGUF elsewhere)
│   ├── mlx/                     # Lightweight Apple Silicon OpenAI-compatible `mlx-lm` server
│   └── ollama/                  # Official `Modelfile.{0.8b,4b,9b}` + one-command registration script
├── src/unimetype_translit/      # Pure-stdlib Python protocol builder, HTTP client, & CLI (`doctor`, `repl`)
└── tests/                       # Contract tests for wire formatting, model detection, & dataset schema
```

---

## License

Code, `Modelfile`s, protocol specifications, and evaluation scripts in this repository—along with all 9 official `UnimeType/Transliteration-2.0` checkpoints on Hugging Face—are licensed under **[Apache License 2.0](./LICENSE)**.
