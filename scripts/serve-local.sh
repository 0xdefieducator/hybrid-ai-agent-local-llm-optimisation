#!/usr/bin/env bash
# Serve the local Ornith model on Metal. Keep this terminal open while using it.
set -euo pipefail

context="${1:-131072}"
model="${HERMES_MODEL_PATH:-$HOME/hermes/models/ornith-1.0-9b-Q6_K.gguf}"
server="${LLAMA_SERVER_BIN:-$HOME/hermes/llama.cpp/build/bin/llama-server}"
alias_name="${HERMES_LOCAL_ALIAS:-ornith}"

if [[ ! -f "$model" || ! -x "$server" ]]; then
  printf 'Set HERMES_MODEL_PATH and LLAMA_SERVER_BIN to existing files.\n' >&2
  exit 1
fi

exec "$server" -m "$model" --alias "$alias_name" \
  -fa on -ctk q8_0 -ctv q8_0 -ngl 99 -np 1 --mlock \
  -c "$context" --host 127.0.0.1 --port 8080 --jinja
