<p align="center">
  <img src="./assets/hero-editorial.png" alt="UnimeType Transliteration 2.0 — 12 语种端侧离线输入法音译引擎" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/UnimeType/transliteration/actions"><img src="https://github.com/UnimeType/transliteration/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://huggingface.co/UnimeType"><img src="https://img.shields.io/badge/Hugging%20Face-9%20个官方模型仓%20(v2.6)-1D1D1F?style=flat" alt="Hugging Face Models" /></a>
  <a href="https://huggingface.co/spaces/UnimeType/Transliteration-Playground"><img src="https://img.shields.io/badge/在线试玩-浏览器%20WASM%20与实时对比-515154?style=flat" alt="Playground" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-6E6E73?style=flat" alt="License: Apache-2.0" /></a>
</p>

<p align="center">
  <a href="./README.md">English</a> · <b>简体中文</b> · <a href="./docs/PROTOCOL.md">Short-v3 协议规范</a> · <a href="./docs/UNIMETYPE_SETUP.md">客户端接入指南</a> · <a href="https://unimetype.com/zh/download">下载 UnimeType 键盘</a>
</p>

---

# UnimeType Transliteration 2.0 (`v2.6`)

本仓库提供 **UnimeType Transliteration 2.0**（`0.8B`、`4B`、`9B` 三档 Apache-2.0 开源权重）的官方本地推理脚手架、`unimetype-convert-short-v3` 零提示词协议参考实现、Ollama 官方 `Modelfile` 以及本地延迟与准确率自测工具。

**[UnimeType](https://unimetype.com/zh)** 的核心定位只有一件事，就是**一个键盘输入多种语言，跨应用切换与日常打字再也不用切换键盘**。你可以把系统键盘固定在干净的英文 ASCII 状态——在 **Figma、Photoshop、Blender** 里按单键快捷键不会被中文候选框吃掉，在 **Overleaf** 里敲 `\cite{}` 和半角公式不会蹦出全角标点，打游戏按 **WASD / Shift** 不会突然切出输入法条，在 **WhatsApp / Excel** 报价单和**微信**工厂群之间来回切窗口也不用先看右上角输入法图标；需要输出母语或双语混排时，直接用拼音加英文一口气敲完，按一下 **Caps Lock / 转换** 即可就地成文。

---

## 为什么要专门训练端侧输入法权重？

如果直接拿通用对话大模型做输入法转换，每次按键都得塞进两三千 Token 的系统提示词，才能管住模型不搭话、不乱翻译英文术语、不改坏 URL 和代码片段。放到本机硬件上，光是每次重新计算这几千个系统提示词 Token，首字延迟就会明显拖慢打字手感。

**Transliteration 2.0 (`v2.6`)** 基于非量化 BF16 原生基座 `Qwen/Qwen3.5` 微调，把转换规则与边界守卫直接写进了模型权重：

- **零系统提示词开销（`unimetype-convert-short-v3`）**：请求时 `system` 为空、`temperature = 0`，只发送单行紧凑 JSON，彻底省去系统提示词预填充耗时。
- **首 Token 直接出字（零思考延迟）**：MLX、Safetensors 与 GGUF 全系内置非思考版 `chat_template.jinja`（固定闭合 `<think>\n\n</think>\n\n`），推理时第一个生成的 Token 就是转换结果。
- **覆盖 12 种语言 / 13 种输出模式**：支持**中文**（无声调拼音）、**日文**（罗马字转汉字假名 `natural` 及纯假名 `kana`）、**印地语**（Hinglish）、**阿拉伯语**（Arabizi）、**俄语**、**希腊语**、**越南语**、**西班牙语**、**法语**、**葡萄牙语**、**德语**和**意大利语**，并原生保留句内搭配的**英语**词汇。
- **代码与专有符号原样保留**：句内的英文专业词、`@用户名`、`#Issue` 编号、URL、色值（如 `#FAF9F5`）、文件路径、命令行参数及 LaTeX 命令（`\cite{...}`）原封不动。
- **盲打邻键纠错、动态词库与同音换词终止符**：自动修复高速盲打常见的邻键颠倒（如 `shujuuk` → `数据库`、`yanchanghiu` → `演唱会`、`yanuhuo` → `验货`），精准响应 `lexicon` 自定义人名/品牌词而不误伤同音日常词，并在 `reconvert` 候选耗尽时返回 `UNIMETYPE_NO_ALTERNATIVE`。

---

## 官方 `v2.6` 开源模型矩阵（Apache-2.0）

全部 9 个官方模型仓库均已发布在 Hugging Face，附带不可变 `v2.6` Git 标签与完整的 SHA-256 校验清单：

| 模型档位与适用硬件 | Apple Silicon (`MLX 6-bit`) | PyTorch / vLLM (`BF16 Safetensors`) | `llama.cpp` / Ollama / LM Studio (`GGUF`) |
| --- | --- | --- | --- |
| **`0.8B`** · 8 GB 轻薄本、移动端与浏览器 WASM（约 `0.6 GB`） | [`Transliteration-2.0-0.8B`](https://huggingface.co/UnimeType/Transliteration-2.0-0.8B) | [`0.8B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-2.0-0.8B-Safetensors) | [`0.8B-GGUF`](https://huggingface.co/UnimeType/Transliteration-2.0-0.8B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`4B`** · 日常桌面主力推荐（约 `2.6–3.2 GB`） | [`Transliteration-2.0-4B`](https://huggingface.co/UnimeType/Transliteration-2.0-4B) | [`4B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-2.0-4B-Safetensors) | [`4B-GGUF`](https://huggingface.co/UnimeType/Transliteration-2.0-4B-GGUF) (`Q4_K_M` · `Q8_0`) |
| **`9B`** · 旗舰离线精度（约 `5.7–6.8 GB`，核心集超越云端基线） | [`Transliteration-2.0-9B`](https://huggingface.co/UnimeType/Transliteration-2.0-9B) | [`9B-Safetensors`](https://huggingface.co/UnimeType/Transliteration-2.0-9B-Safetensors) | [`9B-GGUF`](https://huggingface.co/UnimeType/Transliteration-2.0-9B-GGUF) (`Q4_K_M` · `Q8_0`) |

免安装浏览器直接试玩：**[UnimeType/Transliteration-Playground](https://huggingface.co/spaces/UnimeType/Transliteration-Playground)**。

---

## 一键启动本机推理服务

先克隆本仓库：

```bash
git clone https://github.com/UnimeType/transliteration.git
cd transliteration
```

以下四种启动脚本注册的模型 ID 均包含 `transliteration-2.0`——你在 **[UnimeType 桌面客户端](https://unimetype.com/zh/download)** 填入后，客户端会自动识别并开启零系统提示词的 `unimetype-convert-short-v3` 紧凑协议，草稿全程不离开 `127.0.0.1`。

### 1. Ollama（支持 `macOS` · `Windows` · `Linux`）

直接从 Hugging Face 拉取官方 GGUF，并自动写入非思考模式 ChatML 模板与停止词：

```bash
./runtimes/ollama/register_ollama.sh 4b   # 可选 0.8b / 4b / 9b
```

- **Base URL**：`http://127.0.0.1:11434/v1`
- **Model ID**：`transliteration-2.0-4b`

### 2. LM Studio（Apple Silicon 自动选 `MLX 6-bit`，Windows/Linux 自动选 `GGUF`）

```bash
./runtimes/lmstudio/setup_lms.sh 4B       # 可选 0.8B / 4B / 9B
```

- **Base URL**：`http://127.0.0.1:1234/v1`
- **Model ID**：`unimetype/transliteration-2.0-4b`

### 3. Apple Silicon 原生轻量后台服务（`mlx-lm`）

不想开图形界面时，可以用 `uv` 一行命令在 Mac 后台常驻运行 MLX 6-bit 引擎：

```bash
uv run --with mlx-lm python3 runtimes/mlx/serve_mlx.py --tier 4B --port 8080
```

- **Base URL**：`http://127.0.0.1:8080/v1`
- **Model ID**：`UnimeType/Transliteration-2.0-4B`

### 4. `llama.cpp`（`llama-server`，显式关闭推理思考）

```bash
./runtimes/llamacpp/serve_llamacpp.sh 4B Q4_K_M 8080
```

- **Base URL**：`http://127.0.0.1:8080/v1`
- **Model ID**：`unimetype/transliteration-2.0-4b`

---

## 命令行诊断、交互式试打与代码调用（零第三方依赖）

`src/unimetype_translit` 仅使用 Python 标准库（`>= 3.10`），访问 `127.0.0.1` / `localhost` 时会自动绕过系统代理软件（Clash / Surge 等），避免本机请求误走代理报错。

```bash
# 1. 检查本机推理端口连通性、鉴权开关与 Short-v3 模型名匹配状态
PYTHONPATH=src python3 -m unimetype_translit.cli doctor

# 2. 终端直接测试双语转换并查看本机耗时
PYTHONPATH=src python3 -m unimetype_translit.cli convert \
  "gang zai Figma li tiaohao navigation bar de auto layout, ni an V qie hui move tool kan xia" \
  -l zh -v

# 3. 进入交互式试打模式（输入 `/r` 测试同音换词）
PYTHONPATH=src python3 -m unimetype_translit.cli repl -l zh
```

完整协议字段说明请查阅 **[`docs/PROTOCOL.md`](./docs/PROTOCOL.md)**，桌面端 UnimeType 键盘配置步骤请查阅 **[`docs/UNIMETYPE_SETUP.md`](./docs/UNIMETYPE_SETUP.md)**。

---

## 模型评测与本机自测基准

### 1. 留出集评测对比（端侧 `v2.6` 零提示词 vs 云端基线）

三档 `v2.6` 离线模型均在 **`0` 系统提示词 Token**（`temperature = 0`）下运行，与携带约 2,800 Token 生产级系统提示词的云端基线模型 `DeepSeek V4.1 Flash` 同台对比，所有评测集与训练集保持 `0.00%` 零重叠：

| 模型档位 | 系统提示词开销 | `708` 核心对齐集 | `Core-5` (`773` 题) | 12 语种 / 13 模式 (`1,573` 题) | `Dogfood-30` 真机痛点集 | `OOD-Unseen-20` 盲打纠错率 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| **`DeepSeek V4.1 Flash`（云端基线）** | ~2,800 tok | 90.82% | 90.30% | **93.20%** | **76.7%** | **90.0%** (18/20) |
| **`Transliteration-2.0-0.8B` (`v2.6`)** | **0 tok** | 72.32% | 71.15% | 69.99% | 36.7% | 45.0% (9/20) |
| **`Transliteration-2.0-4B` (`v2.6`)** | **0 tok** | 89.12% | 87.45% | 88.11% | 56.7% | 75.0% (15/20) |
| **`Transliteration-2.0-9B` (`v2.6`)** | **0 tok** | **92.09%** (`+1.27 pp`) | **90.94%** (`+0.64 pp`) | 91.54% | **76.7%**（持平云端） | **90.0%**（18/20，持平云端） |

### 2. 在你自己的电脑上跑一遍 60 题真实场景 Smoke Eval

[`eval/smoke_60.jsonl`](./eval/smoke_60.jsonl) 手工收录了 **60 条「1 门母语 + 英语」真实盲打输入**，涵盖**设计作图（Figma / Blender / Photoshop）**、**论文科研（Overleaf / LaTeX / arXiv）**、**跨境外贸（WhatsApp / Excel SKU / FOB 报价）**、**日常聊天**、**命令行与代码边界保护**以及**邻键盲打纠错 / 自定义词库 / 同音换词**，覆盖全部 12 语种 13 模式：

```bash
python3 eval/eval_local.py --base-url http://127.0.0.1:11434/v1 --model transliteration-2.0-4b
```

Apple Silicon 本机 `mlx-lm` 实测参考数据：

| 本机模型档位 | 标点与空格归一准确率 | 专有符号边界保留率（共 `99` 处） | P50 延迟 | P95 延迟 |
| --- | ---: | ---: | ---: | ---: |
| **`Transliteration-2.0-0.8B`** (`MLX 6-bit`) | 40.0% | 97.0% (`96/99`) | **98 ms** | 145 ms |
| **`Transliteration-2.0-4B`** (`MLX 6-bit`) | 75.0% | **100.0%** (`99/99`) | **376 ms** | 533 ms |
| **`Transliteration-2.0-9B`** (`MLX 4-bit`) | **78.3%** | **100.0%** (`99/99`) | **722 ms** | 1,046 ms |

---

## 开源许可

本仓库内的全部代码、`Modelfile`、协议文档与评测脚本，以及 Hugging Face 上的 9 个官方 `UnimeType/Transliteration-2.0` 模型权重均采用 **[Apache License 2.0](./LICENSE)** 开源协议。
