#!/usr/bin/env bash
# Auto-generated guard hook for: nano-banana-v2
# Blocks writes to protected paths unless explicitly overridden.

set -euo pipefail

FILE_PATH="${1:-}"

if [ -z "$FILE_PATH" ]; then
  echo "Usage: guard-writes.sh <file-path>" >&2
  exit 1
fi

BLOCKED_PATTERNS=(
  "node_modules/"
  ".env"
  ".env.*"
  "package-lock.json"
  "pnpm-lock.yaml"
  "yarn.lock"
  "bun.lockb"
  "pyproject.toml"
  "setup.py"
  "setup.cfg"
)

for pattern in "${BLOCKED_PATTERNS[@]}"; do
  case "$FILE_PATH" in
    *"$pattern"*)
      echo "BLOCKED: Writing to '$FILE_PATH' is not allowed (matched: $pattern)." >&2
      echo "If this is intentional, pass --force to override." >&2
      exit 1
      ;;
  esac
done

exit 0
