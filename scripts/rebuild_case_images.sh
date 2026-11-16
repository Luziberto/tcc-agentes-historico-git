#!/usr/bin/env bash
# Rebuild the V/F images of one main-experiment case from its audit worktrees.
# Only needed to re-run a diagnostic locally; does not touch the frozen sample.
set -euo pipefail
CASE_ID="${1:?uso: rebuild_case_images.sh main-case-NN}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PKG="cases/private/$CASE_ID"
AUDIT="artifacts/$CASE_ID-audit"
BUILD="artifacts/case-image-build/$CASE_ID"

for path in "$PKG/Dockerfile" "$PKG/deps.pinned.txt" "$AUDIT/v" "$AUDIT/f"; do
  [ -e "$path" ] || { echo "faltando: $path" >&2; exit 1; }
done

for label in v f; do
  tag_suffix=$([ "$label" = v ] && echo vulnerable || echo fixed)
  tree="$AUDIT/$label"
  if [ -f "$tree/.gitmodules" ]; then
    echo "== submodule init $CASE_ID/$label"
    git -C "$tree" submodule update --init --recursive
  fi
  ctx="$BUILD/$label"
  rm -rf "$ctx"
  mkdir -p "$ctx"
  if grep -q 'COPY repo' "$PKG/Dockerfile"; then
    mkdir -p "$ctx/repo"
    cp -a "$AUDIT/$label/." "$ctx/repo/"
  else
    cp -a "$AUDIT/$label/." "$ctx/"
  fi
  cp "$PKG/Dockerfile" "$ctx/Dockerfile"
  cp "$PKG/deps.pinned.txt" "$ctx/deps.pinned.txt"
  echo "== build tcc-pilot/$CASE_ID:$tag_suffix"
  docker build -t "tcc-pilot/$CASE_ID:$tag_suffix" "$ctx"
done

rm -rf "$BUILD"
docker images --no-trunc --format '{{.Repository}}:{{.Tag}} {{.ID}}' | grep "tcc-pilot/$CASE_ID"
