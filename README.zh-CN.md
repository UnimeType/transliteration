<p align="center">
  <img src="./assets/hero-editorial.png" alt="UnimeType Transliteration — 端侧离线输入法音译引擎" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/UnimeType/transliteration/actions"><img src="https://github.com/UnimeType/transliteration/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://huggingface.co/UnimeType"><img src="https://img.shields.io/badge/Hugging%20Face-3.5--zh%20与%203.4%20官方模型仓-1D1D1F?style=flat" alt="Hugging Face Models" /></a>
  <a href="https://huggingface.co/spaces/UnimeType/Transliteration-Playground"><img src="https://img.shields.io/badge/在线试玩-GGUF%20实时对比与浏览器%20WASM-515154?style=flat" alt="Playground" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-6E6E73?style=flat" alt="License: Apache-2.0" /></a>
</p>

<p align="center">
  <a href="./README.md">English</a> · <b>简体中文</b> · <a href="./docs/PROTOCOL.md">Short-v3 协议规范</a> · <a href="./docs/UNIMETYPE_SETUP.md">客户端接入指南</a> · <a href="https://unimetype.com/zh/download">下载 UnimeType 键盘</a>
</p>

---

# UnimeType Transliteration（`3.5 zh-en` 与 `3.4`）

本仓库提供 **UnimeType Transliteration** 开源端侧输入法权重的官方本地推理脚手架、`unimetype-convert-short-v3` 零提示词协议参考实现、Ollama 官方 `Modelfile` 以及本机延迟与准确率自测工具，全部模型基于非量化 BF16 `Qwen/Qwen3.5` 训练并以 Apache-2.0 开源：

- **`Transliteration 3.5 zh-en`（`4B` 与 `9B`，中英专项）**：将 100% 参数容量专攻 **中文拼音 + 句内英文**。其中 **`3.5-zh-9B`** 在 `product-v2/chinese` 达到 **`87.2%`（`231/265`，`0` 损坏）**，**超越云端 `DeepSeek V4.1 Flash`（`84.5%`）**，`reconvert` 达 **`93.2%`**；**`3.5-zh-4B`** 在 Apple M5 Pro 上实测 **`P50 197 ms`**（快 2 倍），真实打字盲测 `zh_real_stress_60` 达 **`85.0%`（`51/60`）**。
- **`Transliteration 3.4`（`4B`，12 语种推荐主力）**：覆盖 **12 种语言 / 13 种输出模式**（中、日、印、阿、俄、希、越及西/法/葡/德/意语），配合端侧 `UMLT` v1 二进制词格在 12 语 `product-v2` 达到 **`74.0%`（`1,436/1,941`，`0 / 2,342` 损坏）**——**以不到一半的体积反超旧版 `3.0-9B`（`59.4%`）`+14.6 pp`**。（超轻量场景保留 `3.0-2B` 与 `3.0-0.8B`。）

**[UnimeType](https://unimetype.com/zh)** 的核心定位只有一件事：**一个键盘输入多种语言，跨应用切换与日常打字再也不用切换键盘**。你可以把系统键盘固定在干净的英文 ASCII 状态——在 **Figma、Photoshop、Blender** 里按单键快捷键不会被中文候选框吃掉，在 **Overleaf** 里敲 `\cite{}` 和半角公式不会蹦出全角标点，打游戏按 **WASD / Shift** 不会突然切出输入法条，在 **WhatsApp / Excel** 报价单和**微信**工厂群之间来回切窗口也不用先看右上角输入法图标；需要输出母语或双语混排时，直接用拼音加英文一口气敲完，按一下 **Caps Lock / 转换** 即可就地成文。

---

## 为什么要专门训练端侧输入法权重？

如果直接拿通用对话大模型做输入法转换，每次按键都得塞进两三千 Token 的系统提示词，才能管住模型不搭话、不乱翻译英文术语、不改坏 URL 和代码片段。放到本机硬件上，光是每次重新计算这几千个系统提示词 Token，首字延迟就会明显拖慢打字手感。

**UnimeType Transliteration** 把转换规则与边界守卫直接写进了模型权重：

- **零系统提示词开销（`unimetype-convert-short-v3`）**：请求时 `system` 为空、`temperature = 0`，只发送单行紧凑 JSON，彻底省去系统提示词预填充耗时。
- **首 Token 直接出字（零思考延迟）**：MLX、Safetensors 与 GGUF 全系内置非思考版 `chat_template.jinja`（固定闭合 `<think>\n\n</think>\n\n`），推理时第一个生成的 Token 就是转换结果。
- **盘古空格与受保护片段零损坏（`0` Damaged）**：句内的英文专业词、`@用户名`、`#Issue` 编号、URL、色值（如 `#FAF9F5`）、文件路径、Markdown 有序列表（`1. ...`）及 LaTeX 命令（`\cite{...}`）原封不动。
- **模糊音/快打纠错、动态词库与整句 `reconvert`**：修复前后鼻音、平翘舌与高速盲打邻键颠倒，精准响应 `lexicon` 个人词库，并在 `reconvert` 候选耗尽时返回 `UNIMETYPE_NO_ALTERNATIVE`。

---

## 官方开源模型矩阵（Apache-2.0）

全部官方模型仓库均发布在 Hugging Face，附带不可变 Git 标签与完整的 SHA-256 校验清单（`PROVENANCE.json` & `SHA256SUMS`）：

### 1. 中英双语专项 — `Transliteration 3.5 zh-en` *（最新 · `v3.5-zh`）*

| 模型档位与核心指标 | Apple Silicon (`MLX 6-bit`) | PyTorch / vLLM (`BF16 Safetensors`) | `llama.cpp` / Ollama / LM Studio (`GGUF`) |
| --- | --- | --- | --- |
| **`3.5-zh-9B`** · 中英旗舰（`~5.7–7.3 GB`，`P50 401 ms`，**`pv2-zh 87.2%` 超越云端 DeepSeek**，`reconvert 93.2%`） | [`Transliteration-3.5-zh-9B`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-9B) | [`9B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-9B-Safetensors) | [`9B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-9B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`3.5-zh-4B`** · 中英极速（`~2.7–3.4 GB`，**`P50 197 ms`**，**真实盲测 `stress60 85.0%`**，`trace_15 7/15`） | [`Transliteration-3.5-zh-4B`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-4B) | [`4B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-4B-Safetensors) | [`4B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.5-zh-4B-GGUF) (`Q4_K_M` · `Q8_0`) |

### 2. 12 语种通用线 — `Transliteration 3.4` *（推荐主力）* 与 `3.0` 超轻量档

| 模型档位与适用硬件 | Apple Silicon (`MLX 6-bit`) | PyTorch / vLLM (`BF16 Safetensors`) | `llama.cpp` / Ollama / LM Studio (`GGUF`) |
| --- | --- | --- | --- |
| **`3.4-4B`** · **12 语种推荐默认**（约 `2.7–3.4 GB`，**`74.0%` 反超 `3.0-9B` `+14.6 pp`**，`0` 损坏） | [`Transliteration-3.4-4B`](https://huggingface.co/UnimeType/Transliteration-3.4-4B) | [`4B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.4-4B-Safetensors) | [`4B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.4-4B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`3.0-2B`** · 紧凑笔记本（约 `1.4–2.1 GB`） | [`Transliteration-3.0-2B`](https://huggingface.co/UnimeType/Transliteration-3.0-2B) | [`2B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.0-2B-Safetensors) | [`2B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.0-2B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`3.0-0.8B`** · 轻薄本与浏览器 WASM（约 `0.6–0.8 GB`） | [`Transliteration-3.0-0.8B`](https://huggingface.co/UnimeType/Transliteration-3.0-0.8B) | [`0.8B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-3.0-0.8B-Safetensors) | [`0.8B-GGUF`](https://huggingface.co/UnimeType/Transliteration-3.0-0.8B-GGUF) (`Q4_K_M` · `Q8_0`) |

<details>
<summary>历史归档版本（在 Hugging Face 保持公开以兼容旧客户端与脚本）</summary>

- **已由 `3.4-4B` 替代的 `v3.0`（`4B`、`9B`）**：[`3.0-4B`](https://huggingface.co/UnimeType/Transliteration-3.0-4B) · [`3.0-9B`](https://huggingface.co/UnimeType/Transliteration-3.0-9B)
- **历史 `v2.0`（`0.8B`、`4B`、`9B`）**：[`2.0-0.8B`](https://huggingface.co/UnimeType/Transliteration-2.0-0.8B) · [`2.0-4B`](https://huggingface.co/UnimeType/Transliteration-2.0-4B) · [`2.0-9B`](https://huggingface.co/UnimeType/Transliteration-2.0-9B)
- **历史 `v1.0`（`4B`）**：[`Transliteration-4B`](https://huggingface.co/UnimeType/Transliteration-4B)

</details>

免安装浏览器直接试玩：**[UnimeType/Transliteration-Playground](https://huggingface.co/spaces/UnimeType/Transliteration-Playground)**。

---

## 一键启动本机推理服务

先克隆本仓库：

```bash
git clone https://github.com/UnimeType/transliteration.git
cd transliteration
```

以下四种启动脚本注册的模型 ID 均包含 `transliteration-3.`——你在 **[UnimeType 桌面客户端](https://unimetype.com/zh/download)** 填入后，客户端会自动开启零系统提示词的 `unimetype-convert-short-v3` 紧凑协议（附带音节切分 `seg` 与中文 `v4` 词格提示），草稿全程不离开 `127.0.0.1`。

### 1. Ollama（支持 `macOS` · `Windows` · `Linux`）

```bash
./runtimes/ollama/register_ollama.sh zh-9b   # 中英旗舰（或 zh-4b）
./runtimes/ollama/register_ollama.sh 4b      # 12 语种推荐主力（3.4-4b；或 2b / 0.8b）
```

- **Base URL**：`http://127.0.0.1:11434/v1`
- **Model ID**：`transliteration-3.5-zh-9b` / `transliteration-3.5-zh-4b` / `transliteration-3.4-4b`

### 2. LM Studio（Apple Silicon 自动选 `MLX 6-bit`，Windows/Linux 自动选 `GGUF`）

```bash
./runtimes/lmstudio/setup_lms.sh zh-9B       # 中英旗舰（或 zh-4B）
./runtimes/lmstudio/setup_lms.sh 4B          # 12 语种推荐主力（3.4-4B；或 2B / 0.8B）
```

- **Base URL**：`http://127.0.0.1:1234/v1`
- **Model ID**：`transliteration-3.5-zh-9b-mlx` *（Apple Silicon）* 或 `transliteration-3.5-zh-9b` *（GGUF）*

### 3. Apple Silicon 原生轻量后台服务（`mlx-lm`）

```bash
uv run --with mlx-lm python3 runtimes/mlx/serve_mlx.py --tier zh-9B --port 8080
```

- **Base URL**：`http://127.0.0.1:8080/v1`
- **Model ID**：`UnimeType/Transliteration-3.5-zh-9B`

### 4. `llama.cpp`（`llama-server`，显式关闭推理思考）

```bash
./runtimes/llamacpp/serve_llamacpp.sh zh-4B Q4_K_M 8080
```

- **Base URL**：`http://127.0.0.1:8080/v1`
- **Model ID**：`unimetype/transliteration-3.5-zh-4b`

---

## 命令行诊断、交互式试打与代码调用（零第三方依赖）

```bash
PYTHONPATH=src python3 -m unimetype_translit.cli doctor
PYTHONPATH=src python3 -m unimetype_translit.cli convert \
  "gang zai Figma li tiaohao navigation bar de auto layout, ni an V qie hui move tool kan xia" \
  -l zh -v
PYTHONPATH=src python3 -m unimetype_translit.cli repl -l zh
```

完整协议字段说明请查阅 **[`docs/PROTOCOL.md`](./docs/PROTOCOL.md)**，桌面端 UnimeType 键盘配置步骤请查阅 **[`docs/UNIMETYPE_SETUP.md`](./docs/UNIMETYPE_SETUP.md)**。

---

## 实测基准对比（`Transliteration 3.5 zh-en` vs `3.0` 与云端）

所有离线模型在 **`0` 系统提示词 Token**（`temperature = 0`，Apple M5 Pro `MLX 6-bit`，与评测集保持 `0.00%` 零重叠）下实测：

| 模型 | P50 延迟 | `product-v2/zh` (`/265`) | `pv2 real` (`/55`) | 损坏 | `blind_268` 严 / 宽 | `reconvert` (`/59`) | `lexicon` (`/13`) | `zh_real_stress_60` | `jianpin_72` | `trace_15` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Kimi K3.1 Pro** *（云端主力）* | `555 ms` | **92.8%** (`246`) | **39/55** | 0 | **97.0%** (`260`) / — | — | — | — | **91.7%** (`66`) | 2/15 |
| **DeepSeek V4.1 Flash** *（云端 `eco`）* | `399 ms` | 84.5% (`224`) | 31/55 | 0 | — | — | — | — | 72.2% (`52`) | — |
| `Transliteration-3.0-4B` *（12 语）* | `255 ms` | 67.5% (`179`) | — | 0 | 81.0% / 87.7% | — | — | 70.0% (`42`) | 30.6% (`22`) | 4/15 |
| `Transliteration-3.0-9B` *（12 语）* | `388 ms` | 71.7% (`190`) | 27/55 | 0 | 83.2% / 89.6% | — | — | — | 33.3% (`24`) | 1/15 |
| **`Transliteration-3.5-zh-4B`** | **`197 ms`** | 82.3% (`218`) | 30/55 | **0** | 86.2% / 87.7% | 84.7% (`50`) | 84.6% (`11`) | **85.0%** (`51`) | 58.3% (`42`) | **7/15** |
| **`Transliteration-3.5-zh-9B`** | `401 ms` | **87.2%** (`231`) | **38/55** | **0** | **89.2% / 89.9%** | **93.2%** (`55`) | **92.3%** (`12`) | 76.7% (`46`) | 55.6% (`40`) | 3/15 |

### 在你自己的电脑上跑 60 题真机 Smoke Eval

```bash
python3 eval/eval_local.py --base-url http://127.0.0.1:1234/v1 --model transliteration-3.5-zh-4b-mlx
```

---

## 开源许可

本项目代码与全部官方模型权重均遵循 **Apache License 2.0**（详见 [`LICENSE`](./LICENSE)）。
