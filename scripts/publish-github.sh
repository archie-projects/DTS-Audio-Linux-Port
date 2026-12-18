#!/usr/bin/env bash
# Push already-committed work to the canonical repository using ordinary Git.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
EXPECTED="https://github.com/archie-projects/DTS-Audio-Linux-Port.git"
cd "$ROOT"

command -v git >/dev/null || { echo "Install Git first." >&2; exit 1; }
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || {
  echo "Clone the canonical repository first:" >&2
  echo "git clone $EXPECTED" >&2
  exit 1
}
if ! git remote get-url origin >/dev/null 2>&1; then
  git remote add origin "$EXPECTED"
fi
CURRENT="$(git remote get-url origin)"
if [[ "$CURRENT" != "$EXPECTED" && "$CURRENT" != "git@github.com:archie-projects/DTS-Audio-Linux-Port.git" ]]; then
  echo "origin points to an unexpected URL: $CURRENT" >&2
  exit 1
fi
if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "Commit your changes first: git add -A && git commit -m 'Describe changes'" >&2
  exit 1
fi
git push
