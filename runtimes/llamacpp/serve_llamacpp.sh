#!/usr/bin/env bash
set -euo pipefail

# Start `llama-server` (llama.cpp) with UnimeType Transliteration 2.0 (v2.6) GGUF.
# Reasoning tokens are disabled (`--reasoning off`) for zero first-token latency.
#
# Usage:
#   ./runtimes/llamacpp/serve_llamacpp.sh               # defaults to 4B Q4_K_M on :8080
#   ./runtimes/llamacpp/serve_llamacpp.sh 0.8B Q8_0
#   ./runtimes/llamacpp/serve_llamacpp.sh 9B Q4_K_M 8080

RAW_TIER="${1:-4B}"
QUANT="${2:-Q4_K_M}"
PORT="${3:-8080}"

case "${RAW_TIER}" in
  0.8b|0.8B|08b) TIER="0.8B" ;;
  4b|4B)         TIER="4B" ;;
  9b|9B)         TIER="9B" ;;
  *)
    echo "Unsupported tier '${RAW_TIER}'. Choose one of: 0.8B, 4B, 9B" >&2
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

HF_REPO="UnimeType/Transliteration-2.0-${TIER}-GGUF"
HF_FILE="Transliteration-2.0-${TIER}-Convert-${QUANT}.gguf"
ALIAS="unimetype/transliteration-2.0-${TIER,,}"

echo "==> Starting llama-server (${HF_REPO} / ${HF_FILE}) on http://127.0.0.1:${PORT}/v1 ..."
exec llama-server \
  --hf-repo "${HF_REPO}" \
  --hf-file "${HF_FILE}" \
  --alias "${ALIAS}" \
  --host 127.0.0.1 \
  --port "${PORT}" \
  -c 1024 \
  -np 1 \
  --reasoning off \
  --no-webui
