#!/usr/bin/env bash
set -euo pipefail

model="${HERMES_CLOUD_MODEL:?Set HERMES_CLOUD_MODEL to an OpenRouter model slug}"
hermes config set model.provider openrouter
hermes config set model.base_url https://openrouter.ai/api/v1
hermes config set model.default "$model"
printf 'Hermes now points to OpenRouter model %s.\n' "$model"
