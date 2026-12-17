#!/bin/bash
# Secret-scan, commit and push the edits-reel-skills repo. Usage: publish.sh "commit message"
set -e
REPO="$(cd "$(dirname "$(realpath "$0")")/../../.." && pwd)"
cd "$REPO"
git rev-parse --is-inside-work-tree >/dev/null
bash .githooks/pre-commit-scan.sh
git add -A
if git diff --cached --quiet; then echo "nothing to publish"; exit 0; fi
git commit -q -m "${1:-skill: update lessons}"
git push -q && echo "pushed: $(git log -1 --format='%h %s')"
