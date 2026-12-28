#!/usr/bin/env bash
set -euo pipefail

# Start `llama-server` (llama.cpp) with UnimeType Transliteration 3.5 zh-en or 3.0 GGUF.
# Reasoning tokens are disabled (`--reasoning off`) for zero first-token latency.
#
# Usage:
#   ./runtimes/llamacpp/serve_llamacpp.sh zh-9B Q4_K_M 8080
#   ./runtimes/llamacpp/serve_llamacpp.sh zh-4B Q4_K_M 8080
#   ./runtimes/llamacpp/serve_llamacpp.sh 4B Q4_K_M 8080

RAW_TIER="${1:-4B}"
QUANT="${2:-Q4_K_M}"
PORT="${3:-8080}"

case "${RAW_TIER}" in
  zh-4b|zh-4B|3.5-zh-4b|3.5-zh-4B)
    HF_REPO="UnimeType/Transliteration-3.5-zh-4B-GGUF"
    HF_FILE="Transliteration-3.5-zh-4B-Convert-${QUANT}.gguf"
    ALIAS="unimetype/transliteration-3.5-zh-4b"
    ;;
  zh-9b|zh-9B|3.5-zh-9b|3.5-zh-9B)
    HF_REPO="UnimeType/Transliteration-3.5-zh-9B-GGUF"
    HF_FILE="Transliteration-3.5-zh-9B-Convert-${QUANT}.gguf"
    ALIAS="unimetype/transliteration-3.5-zh-9b"
    ;;
  0.8b|0.8B|08b)
    HF_REPO="UnimeType/Transliteration-3.0-0.8B-GGUF"
    HF_FILE="Transliteration-3.0-0.8B-Convert-${QUANT}.gguf"
    ALIAS="unimetype/transliteration-3.0-0.8b"
    ;;
  2b|2B)
    HF_REPO="UnimeType/Transliteration-3.0-2B-GGUF"
    HF_FILE="Transliteration-3.0-2B-Convert-${QUANT}.gguf"
    ALIAS="unimetype/transliteration-3.0-2b"
    ;;
  4b|4B)
    HF_REPO="UnimeType/Transliteration-3.0-4B-GGUF"
    HF_FILE="Transliteration-3.0-4B-Convert-${QUANT}.gguf"
    ALIAS="unimetype/transliteration-3.0-4b"
    ;;
  9b|9B)
    HF_REPO="UnimeType/Transliteration-3.0-9B-GGUF"
    HF_FILE="Transliteration-3.0-9B-Convert-${QUANT}.gguf"
    ALIAS="unimetype/transliteration-3.0-9b"
    ;;
  *)
    echo "Unsupported tier '${RAW_TIER}'. Choose one of: zh-4B, zh-9B, 0.8B, 2B, 4B, 9B" >&2
    exit 1
    ;;
esac

if [[ "${QUANT}" != "Q4_K_M" && "${QUANT}" != "Q8_0" ]]; then
  echo "Unsupported quantization '${QUANT}'. Choose Q4_K_M or Q8_0." >&2
  exit 1
fi

if ! command -v llama-server >/dev/null 2>&1; then
  echo "Error: 'llama-server' not found on PATH. Install llama.cpp (e.g. 'brew install llama.cpp')." >&2
  exit 1
fi

echo "==> Starting llama-server (${HF_REPO} / ${HF_FILE}) on http://127.0.0.1:${PORT}/v1 ..."
exec llama-server \
  --hf-repo "${HF_REPO}" \
  --hf-file "${HF_FILE}" \
  --alias "${ALIAS}" \
  --host 127.0.0.1 \
  --port "${PORT}" \
  -c 2048 \
  -np 1 \
  --reasoning off \
  --no-webui
