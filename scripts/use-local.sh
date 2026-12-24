#!/usr/bin/env bash
set -euo pipefail

hermes config set model.provider custom
hermes config set model.base_url http://127.0.0.1:8080/v1
hermes config set model.default "${HERMES_LOCAL_ALIAS:-ornith}"
printf 'Hermes now points to the local model server.\n'
