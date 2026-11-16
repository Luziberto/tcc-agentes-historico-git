#!/usr/bin/env bash
# Mantém as 5 filas do Composer 2.5 até o prazo ou até a fila zerar.
# Não mata uma célula no meio. Se a ponte derrubar o processo, relança a fila.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
LOCK="$ROOT/logs/composer_all30_watch.lock"
mkdir -p "$ROOT/logs"
exec 9>"$LOCK"
if ! flock -n 9; then
  echo "watch já está no ar"
  exit 1
fi

set -a
# shellcheck disable=SC1091
source "$ROOT/.env"
set +a
if [[ -z "${CURSOR_API_KEY:-}" ]]; then
  echo "CURSOR_API_KEY ausente" >&2
  exit 1
fi

CONFIG="config/composer_all30_v1.0.json"
SHARDS=5
STOP_AT="$(tr -d '[:space:]' < "$ROOT/logs/composer_all30.stop_at")"
STOP_EPOCH="$(date -d "$STOP_AT" +%s)"
export TCC_PHASE_DIAGNOSTICS=1
export PYTHONUNBUFFERED=1

pending() {
  "$ROOT/.venv/bin/python" -u "$ROOT/scripts/run_observational_block.py" \
    --config "$CONFIG" --pending --shard "$1" --shards "$SHARDS"
}

alive() {
  local pidfile="$ROOT/logs/composer_all30_shard${1}.pid"
  [[ -f "$pidfile" ]] || return 1
  local pid
  pid="$(tr -d '[:space:]' < "$pidfile")"
  [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null
}

start_shard() {
  local shard="$1"
  local log="$ROOT/logs/composer_all30_shard${shard}of${SHARDS}_20261112T021349.log"
  echo "==== $(date -Is) start shard ${shard} ====" >> "$log"
  "$ROOT/.venv/bin/python" -u "$ROOT/scripts/run_observational_block.py" \
    --config "$CONFIG" --all --shard "$shard" --shards "$SHARDS" --stop-at "$STOP_AT" \
    >> "$log" 2>&1 &
  echo $! > "$ROOT/logs/composer_all30_shard${shard}.pid"
  echo "$(date -Is) shard ${shard} pid $!"
}

echo "$(date -Is) watch composer-all30 stop_at=$STOP_AT"

# Agente 0 já está na primeira célula. Os outros sobem com folga para a ponte.
for shard in 1 2 3 4; do
  if ! alive "$shard"; then
    start_shard "$shard"
    sleep 20
  fi
done

while [[ "$(date +%s)" -lt "$STOP_EPOCH" ]]; do
  for shard in 0 1 2 3 4; do
    if alive "$shard"; then
      continue
    fi
    left="$(pending "$shard" || echo "")"
    if [[ "$left" == "0" ]]; then
      echo "$(date -Is) shard ${shard} completo"
      continue
    fi
    if [[ -z "$left" ]]; then
      echo "$(date -Is) shard ${shard} pending ilegível; não relanço agora"
      continue
    fi
    echo "$(date -Is) shard ${shard} caiu com ${left} células; relançando"
    start_shard "$shard"
    sleep 20
  done
  sleep 60
done

echo "$(date -Is) prazo $STOP_AT; o watch não relança mais"
