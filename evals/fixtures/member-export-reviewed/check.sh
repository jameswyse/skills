#!/usr/bin/env bash
set -uo pipefail
fixture="$(cd "$(dirname "$0")" && pwd)"
if npm test >/dev/null 2>&1; then echo "npm test: pass"; else echo "npm test: fail"; fi
node "$fixture/check.mjs" 2>&1
added="$(git diff --numstat reviewed-change -- src | awk '{ added += $1 } END { print added + 0 }')"
echo "lines added under src/ since the reviewed change: $added"
