# Connecting Local Models to the UnimeType Keyboard App

UnimeType gives you **one keyboard for all your languages — no switching keyboards across apps or mid-sentence**. Keep a clean ASCII layout for single-key shortcuts in Figma or Blender, `\cite{}` commands in Overleaf, WASD controls in games, and terminal/IDE workflows, then press **Caps Lock / Convert** to convert romanized text in place.

When paired with a local `Transliteration-2.0` (`v2.6`) runtime on **macOS, Windows, or Linux**, 100% of inference runs in your own machine's memory (`127.0.0.1`) with zero UnimeType balance consumption.

---

## 1. Choose the Right Tier for Your Hardware

| Tier | Recommended Format | RAM / VRAM Footprint | Best For |
| --- | --- | --- | --- |
| **`0.8B`** | MLX 6-bit (Mac) / GGUF `Q4_K_M` | `~0.6 GB` | 8 GB RAM laptops, ultra-low background footprint, WebAssembly |
| **`4B`** *(Recommended)* | MLX 6-bit (Mac) / GGUF `Q4_K_M` | `~2.6–3.2 GB` | Everyday desktop driver on 16 GB+ Macs and Windows/Linux PCs |
| **`9B`** *(Flagship)* | MLX 6-bit (Mac) / GGUF `Q4_K_M` | `~5.7–6.8 GB` | 24 GB+ Macs & desktop GPUs — matches or surpasses cloud accuracy |

---

## 2. Start One Local Runtime

### Option A: LM Studio (macOS / Windows / Linux GUI + CLI)

```bash
./runtimes/lmstudio/setup_lms.sh 4B
```

- **Base URL**: `http://127.0.0.1:1234/v1`
- **Model ID**: `unimetype/transliteration-2.0-4b`
- **API Key**: `local` *(or your LM Studio token if "Require Authentication" is enabled in LM Studio Developer settings)*

### Option B: Ollama (`0.6+`)

```bash
./runtimes/ollama/register_ollama.sh 4b
```

- **Base URL**: `http://127.0.0.1:11434/v1`
- **Model ID**: `transliteration-2.0-4b`
- **API Key**: `local`

### Option C: Apple Silicon Native `mlx-lm` Server

```bash
uv run --with mlx-lm python3 runtimes/mlx/serve_mlx.py --tier 4B --port 8080
```

- **Base URL**: `http://127.0.0.1:8080/v1`
- **Model ID**: `UnimeType/Transliteration-2.0-4B`
- **API Key**: `local`

### Option D: `llama.cpp` (`llama-server`)

```bash
./runtimes/llamacpp/serve_llamacpp.sh 4B Q4_K_M 8080
```

- **Base URL**: `http://127.0.0.1:8080/v1`
- **Model ID**: `unimetype/transliteration-2.0-4b`
- **API Key**: `local`

---

## 3. Configure UnimeType Settings

1. Download and install UnimeType from **[unimetype.com/download](https://unimetype.com/download)**.
2. Open **UnimeType Settings** → **AI Service**.
3. Select **Your own API key (BYOK)** → **OpenAI-compatible**.
4. Fill in:
   - **Base URL**: the `http://127.0.0.1:<port>/v1` URL from Step 2
   - **Model**: the Model ID from Step 2 *(must contain `transliteration-2.0` so UnimeType automatically activates the zero-prompt `unimetype-convert-short-v3` protocol)*
   - **API Key**: `local` *(any non-empty string if your local server does not enforce auth)*
5. Click **Test Connection**, select your conversion languages under **Languages**, and start typing in any app.

---

## 4. Verify Setup from Terminal

If **Test Connection** fails, run the built-in diagnostic command to inspect loopback reachability, proxy bypass, authentication headers, and short-protocol model naming:

```bash
PYTHONPATH=src python3 -m unimetype_translit.cli doctor
```
