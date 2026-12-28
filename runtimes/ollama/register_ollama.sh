#!/usr/bin/env bash
set -euo pipefail

# Register UnimeType Transliteration 3.5 zh-en (4B / 9B) or Transliteration 3.0 (0.8B / 2B / 4B / 9B)
# in Ollama with a model name that automatically activates `unimetype-convert-short-v3` in UnimeType apps.
#
# Usage:
#   ./runtimes/ollama/register_ollama.sh zh-9b    # Flagship Chinese + English (beats cloud DeepSeek)
#   ./runtimes/ollama/register_ollama.sh zh-4b    # Ultra-fast Chinese + English (default for zh-en)
#   ./runtimes/ollama/register_ollama.sh 4b       # 12-language global everyday IME (default)
#   ./runtimes/ollama/register_ollama.sh 0.8b | 2b | 9b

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
  0.8b|0.8B|08b)
    MODEL_NAME="transliteration-3.0-0.8b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.0.8b"
    ;;
  2b|2B)
    MODEL_NAME="transliteration-3.0-2b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.2b"
    ;;
  4b|4B)
    MODEL_NAME="transliteration-3.0-4b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.4b"
    ;;
  9b|9B)
    MODEL_NAME="transliteration-3.0-9b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.9b"
    ;;
  *)
    echo "Unsupported tier '${TIER}'. Choose one of: zh-4b, zh-9b, 0.8b, 2b, 4b, 9b" >&2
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
