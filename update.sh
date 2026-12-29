#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
[[ -z "$(git status --porcelain --untracked-files=no)" ]] || { echo 'Commit or stash tracked changes first';exit 1; }
git pull --ff-only
bash install.sh "$@"
