#!/bin/zsh
# Run from launchd every five minutes after configuring the vault and database.
set -e
export PATH="$HOME/.bun/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"

vault="${GBRAIN_VAULT:-$HOME/hermes/ai-vault}"
gbrain import "$vault" --no-embed
