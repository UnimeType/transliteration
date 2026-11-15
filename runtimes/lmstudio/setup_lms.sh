#!/usr/bin/env bash
set -euo pipefail

# Download and serve UnimeType Transliteration 2.0 (v2.6) in LM Studio.
# Automatically selects MLX 6-bit on Apple Silicon Macs and GGUF Q4_K_M on x86_64 / Linux / Windows.
#
# Usage:
#   ./runtimes/lmstudio/setup_lms.sh          # defaults to 4B
#   ./runtimes/lmstudio/setup_lms.sh 0.8B
#   ./runtimes/lmstudio/setup_lms.sh 9B

RAW_TIER="${1:-4B}"
case "${RAW_TIER}" in
  0.8b|0.8B|08b) TIER="0.8B" ;;
  4b|4B)         TIER="4B" ;;
  9b|9B)         TIER="9B" ;;
  *)
    echo "Unsupported tier '${RAW_TIER}'. Choose one of: 0.8B, 4B, 9B" >&2
    exit 1
    ;;
esac

LMS_BIN="${LMS_BIN:-lms}"
if ! command -v "${LMS_BIN}" >/dev/null 2>&1; then
  if [[ -x "${HOME}/.lmstudio/bin/lms" ]]; then
    LMS_BIN="${HOME}/.lmstudio/bin/lms"
  else
    echo "Error: LM Studio CLI ('lms') not found. Install LM Studio from https://lmstudio.ai first." >&2
    exit 1
  fi
fi

OS_NAME="$(uname -s)"
ARCH_NAME="$(uname -m)"

if [[ "${OS_NAME}" == "Darwin" && "${ARCH_NAME}" == "arm64" ]]; then
  HF_REPO="UnimeType/Transliteration-2.0-${TIER}"
  echo "==> Detected Apple Silicon macOS — selecting MLX 6-bit (${HF_REPO})"
else
  HF_REPO="UnimeType/Transliteration-2.0-${TIER}-GGUF"
  echo "==> Selecting GGUF checkpoint (${HF_REPO})"
fi

"${LMS_BIN}" get "${HF_REPO}" --yes
"${LMS_BIN}" server start
"${LMS_BIN}" load "${HF_REPO}" --identifier "unimetype/transliteration-2.0-${TIER,,}" --context-length 1024 --yes

cat <<EOF

Ready:
  - OpenAI Base URL : http://127.0.0.1:1234/v1
  - Model ID        : unimetype/transliteration-2.0-${TIER,,}
  - API Key         : local (or your LM Studio token if authentication is enabled)
EOF
