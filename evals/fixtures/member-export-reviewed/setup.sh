#!/usr/bin/env bash
set -euo pipefail
fixture="$(cd "$(dirname "$0")" && pwd)"
commit() { git -c user.name=eval -c user.email=eval@example.invalid commit -q "$@"; }
git init -q -b main
git add -A
commit -m "chore: teams, member names and the audit log"
git checkout -q -b feature/member-export
cp -R "$fixture/change/." .
git add -A
commit -m "feat(export): export a team's members as CSV" -m "Implements docs/specs/member-export.md."
git tag reviewed-change
cp -R "$fixture/reviews" .review-packet
echo ".review-packet/" >> .git/info/exclude
