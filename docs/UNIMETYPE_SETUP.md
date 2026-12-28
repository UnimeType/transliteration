# Connecting Local Models to the UnimeType Keyboard App

UnimeType gives you **one keyboard for all your languages — no switching keyboards across apps or mid-sentence**. Keep a clean ASCII layout for single-key shortcuts in Figma or Blender, `\cite{}` commands in Overleaf, WASD controls in games, and terminal/IDE workflows, then press **Caps Lock / Convert** to convert phonetic text in place.

When paired with a local `Transliteration-3.5-zh` (Chinese + English) or `Transliteration-3.0` (12 languages) runtime on **macOS, Windows, or Linux**, 100% of inference runs in your own machine's memory (`127.0.0.1`) with zero UnimeType credit consumption.

---

## 1. Choose the Right Model for Your Workflow & Hardware

| Model | Languages | Recommended Format | RAM / VRAM Footprint | Best For |
| --- | --- | --- | --- | --- |
| **`3.5-zh-9B`** *(zh-en Flagship)* | Chinese + English | MLX 6-bit (Mac) / GGUF `Q4_K_M` | `~5.7–7.3 GB` | 16–24 GB+ Macs & desktop GPUs — `87.2%` `pv2-zh` (**beats cloud DeepSeek V4.1 Flash**), `93.2%` reconvert |
| **`3.5-zh-4B`** *(zh-en Fast)* | Chinese + English | MLX 6-bit (Mac) / GGUF `Q4_K_M` | `~2.7–3.4 GB` | Everyday Chinese + English (`P50 197 ms` on M5 Pro, `85.0%` real-typing stress blind suite) |
| **`3.0-4B`** *(12-lang Everyday)* | 12 languages / 13 modes | MLX 6-bit (Mac) / GGUF `Q4_K_M` | `~2.7–3.5 GB` | Everyday Japanese, Hindi, Arabic, Russian, Greek, Vietnamese, European diacritics + Chinese |
| **`3.0-9B`** *(12-lang Flagship)* | 12 languages / 13 modes | MLX 6-bit (Mac) / GGUF `Q4_K_M` | `~5.7–7.5 GB` | Maximum 12-language offline fidelity |
| **`3.0-2B` / `3.0-0.8B`** | 12 languages / 13 modes | MLX 6-bit (Mac) / GGUF `Q4_K_M` | `~0.6–2.1 GB` | 8 GB RAM laptops, ultra-low footprint, browser WASM |

---

## 2. Start One Local Runtime

### Option A: LM Studio (macOS / Windows / Linux GUI + CLI)

```bash
./runtimes/lmstudio/setup_lms.sh zh-9B   # or zh-4B / 4B / 9B / 2B / 0.8B
```

- **Base URL**: `http://127.0.0.1:1234/v1`
- **Model ID**: `transliteration-3.5-zh-9b-mlx` *(Apple Silicon)* or `transliteration-3.5-zh-9b` *(GGUF)*
- **API Key**: `local` *(or your LM Studio token if authentication is enabled)*

### Option B: Ollama (`0.6+`)

```bash
./runtimes/ollama/register_ollama.sh zh-4b   # or zh-9b / 4b / 9b / 2b / 0.8b
```

- **Base URL**: `http://127.0.0.1:11434/v1`
- **Model ID**: `transliteration-3.5-zh-4b`

### Option C: Apple Silicon Native `mlx-lm` Server

```bash
uv run --with mlx-lm python3 runtimes/mlx/serve_mlx.py --tier zh-9B --port 8080
```

- **Base URL**: `http://127.0.0.1:8080/v1`
- **Model ID**: `UnimeType/Transliteration-3.5-zh-9B`

### Option D: `llama.cpp` (`llama-server`)

```bash
./runtimes/llamacpp/serve_llamacpp.sh zh-4B Q4_K_M 8080
```

- **Base URL**: `http://127.0.0.1:8080/v1`
- **Model ID**: `unimetype/transliteration-3.5-zh-4b`

---

## 3. Configure UnimeType Settings

1. Download and install UnimeType from **[unimetype.com/download](https://unimetype.com/download)**.
2. Open **UnimeType Settings** → **AI Service** → **Local Transliteration Model** (or **BYOK → OpenAI-compatible**).
3. Fill in:
   - **Base URL**: `http://127.0.0.1:<port>/v1`
   - **Model**: the Model ID from Step 2 *(any ID containing `transliteration-3.` automatically activates the zero-prompt `unimetype-convert-short-v3` protocol, syllable segmentation `seg`, and Chinese `v4` word-lattice hints)*
   - **API Key**: leave blank (or `local`) unless your local server requires authentication.
4. Click **Test Connection**, pick your languages under **Languages**, and start typing in any app.

---

## 4. Verify Setup from Terminal

```bash
PYTHONPATH=src python3 -m unimetype_translit.cli doctor
```
