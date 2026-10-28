#!/usr/bin/env bash
# Build V/F images for listed main-case-NN ids if vulnerable tag is missing.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
ids=("$@")
if ((${#ids} == 0)); then
  ids=(08 09 10 11 12)
fi
for nn in "${ids[@]}"; do
  CASE_ID="main-case-${nn}"
  if docker image inspect "tcc-pilot/${CASE_ID}:vulnerable" &>/dev/null; then
    echo "skip $CASE_ID (já existe)"
    continue
  fi
  echo "build $CASE_ID"
  ./scripts/rebuild_case_images.sh "$CASE_ID"
done
