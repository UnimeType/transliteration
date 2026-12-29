#!/usr/bin/env bash
set -euo pipefail

# Register UnimeType Transliteration 3.5 zh-en (4B / 9B), 3.4 (4B · 12-language default),
# or 3.0 ultra-lightweight (0.8B / 2B) in Ollama with a model ID that automatically activates
# `unimetype-convert-short-v3` (and 5-language `UMLT` v1 lattice for `3.4`+) in UnimeType apps.
#
# Usage:
#   ./runtimes/ollama/register_ollama.sh zh-9b    # Flagship Chinese + English (beats cloud DeepSeek)
#   ./runtimes/ollama/register_ollama.sh zh-4b    # Ultra-fast Chinese + English (197 ms P50)
#   ./runtimes/ollama/register_ollama.sh 4b       # Recommended 12-language universal (Transliteration 3.4-4B)
#   ./runtimes/ollama/register_ollama.sh 2b | 0.8b  # Ultra-lightweight 12-language (Transliteration 3.0)

TIER="${1:-4b}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "${TIER}" in
  zh-4b|zh-4B|3.5-zh-4b|3.5-zh-4B)
    MODEL_NAME="transliteration-3.5-zh-4b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.3.5-zh-4b"
    ;;
  zh-9b|zh-9B|3.5-zh-9b|3.5-zh-9B)
    MODEL_NAME="transliteration-3.5-zh-9b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.3.5-zh-9b"
    ;;
  4b|4B|3.4-4b|3.4-4B)
    MODEL_NAME="transliteration-3.4-4b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.3.4-4b"
    ;;
  0.8b|0.8B|08b|3.0-0.8b)
    MODEL_NAME="transliteration-3.0-0.8b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.0.8b"
    ;;
  2b|2B|3.0-2b)
    MODEL_NAME="transliteration-3.0-2b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.2b"
    ;;
  3.0-4b|3.0-4B)
    MODEL_NAME="transliteration-3.0-4b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.4b"
    ;;
  9b|9B|3.0-9b|3.0-9B)
    MODEL_NAME="transliteration-3.0-9b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.9b"
    ;;
  *)
    echo "Unsupported tier '${TIER}'. Recommended: zh-4b, zh-9b, 4b (3.4-4b), 2b, 0.8b (legacy: 3.0-4b, 3.0-9b)" >&2
    exit 1
    ;;
esac

if ! command -v ollama >/dev/null 2>&1; then
  echo "Error: 'ollama' CLI not found. Install Ollama 0.6+ from https://ollama.com first." >&2
  exit 1
fi

echo "==> Registering ${MODEL_NAME} from ${MODELFILE} ..."
ollama create "${MODEL_NAME}" -f "${MODELFILE}"

cat <<EOF

Ready:
  - OpenAI Base URL : http://127.0.0.1:11434/v1
  - Model ID        : ${MODEL_NAME}
  - API Key         : local

In UnimeType Settings -> AI Service -> Local Transliteration Model (or OpenAI-compatible BYOK),
enter the Base URL and Model ID above, then click Test Connection.
EOF
