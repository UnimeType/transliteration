#!/usr/bin/env bash
set -euo pipefail

# Register UnimeType Transliteration 2.0 (v2.6) in Ollama with a model name
# that automatically activates `unimetype-convert-short-v3` in UnimeType apps.
#
# Usage:
#   ./runtimes/ollama/register_ollama.sh          # defaults to 4b
#   ./runtimes/ollama/register_ollama.sh 0.8b
#   ./runtimes/ollama/register_ollama.sh 9b

TIER="${1:-4b}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

case "${TIER}" in
  0.8b|0.8B|08b)
    MODEL_NAME="transliteration-2.0-0.8b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.0.8b"
    ;;
  4b|4B)
    MODEL_NAME="transliteration-2.0-4b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.4b"
    ;;
  9b|9B)
    MODEL_NAME="transliteration-2.0-9b"
    MODELFILE="${SCRIPT_DIR}/Modelfile.9b"
    ;;
  *)
    echo "Unsupported tier '${TIER}'. Choose one of: 0.8b, 4b, 9b" >&2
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

In UnimeType Settings -> AI Service -> Your own API key (OpenAI-compatible),
enter the Base URL and Model ID above, then click Test Connection.
EOF
