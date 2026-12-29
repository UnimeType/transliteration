#!/usr/bin/env bash
set -euo pipefail

# Download and serve UnimeType Transliteration 3.5 zh-en (4B / 9B), 3.4 (4B · 12-language default),
# or 3.0 ultra-lightweight (0.8B / 2B) in LM Studio. Automatically selects MLX 6-bit on Apple Silicon
# Macs and GGUF on x86_64/Linux/Windows.
#
# Usage:
#   ./runtimes/lmstudio/setup_lms.sh zh-9B   # Flagship Chinese + English
#   ./runtimes/lmstudio/setup_lms.sh zh-4B   # Ultra-fast Chinese + English
#   ./runtimes/lmstudio/setup_lms.sh 4B      # Recommended 12-language universal (Transliteration 3.4-4B)
#   ./runtimes/lmstudio/setup_lms.sh 2B | 0.8B

RAW_TIER="${1:-4B}"
case "${RAW_TIER}" in
  zh-4b|zh-4B|3.5-zh-4b|3.5-zh-4B)
    REPO_BASE="UnimeType/Transliteration-3.5-zh-4B"
    IDENT="transliteration-3.5-zh-4b"
    ;;
  zh-9b|zh-9B|3.5-zh-9b|3.5-zh-9B)
    REPO_BASE="UnimeType/Transliteration-3.5-zh-9B"
    IDENT="transliteration-3.5-zh-9b"
    ;;
  4b|4B|3.4-4b|3.4-4B)
    REPO_BASE="UnimeType/Transliteration-3.4-4B"
    IDENT="transliteration-3.4-4b"
    ;;
  0.8b|0.8B|08b|3.0-0.8b)
    REPO_BASE="UnimeType/Transliteration-3.0-0.8B"
    IDENT="transliteration-3.0-0.8b"
    ;;
  2b|2B|3.0-2b)
    REPO_BASE="UnimeType/Transliteration-3.0-2B"
    IDENT="transliteration-3.0-2b"
    ;;
  3.0-4b|3.0-4B)
    REPO_BASE="UnimeType/Transliteration-3.0-4B"
    IDENT="transliteration-3.0-4b"
    ;;
  9b|9B|3.0-9b|3.0-9B)
    REPO_BASE="UnimeType/Transliteration-3.0-9B"
    IDENT="transliteration-3.0-9b"
    ;;
  *)
    echo "Unsupported tier '${RAW_TIER}'. Recommended: zh-4B, zh-9B, 4B (3.4-4B), 2B, 0.8B (legacy: 3.0-4B, 3.0-9B)" >&2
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
  HF_REPO="${REPO_BASE}"
  IDENT="${IDENT}-mlx"
  echo "==> Detected Apple Silicon macOS — selecting MLX 6-bit (${HF_REPO})"
else
  HF_REPO="${REPO_BASE}-GGUF"
  echo "==> Selecting GGUF checkpoint (${HF_REPO})"
fi

"${LMS_BIN}" get "${HF_REPO}" --yes
"${LMS_BIN}" server start
"${LMS_BIN}" load "${HF_REPO}" --identifier "${IDENT}" --context-length 2048 --parallel 1 --yes

cat <<EOF

Ready:
  - OpenAI Base URL : http://127.0.0.1:1234/v1
  - Model ID        : ${IDENT}
  - API Key         : local (or your LM Studio token if authentication is enabled)
EOF
