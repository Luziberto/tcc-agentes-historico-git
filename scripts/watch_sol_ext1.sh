#!/usr/bin/env bash
# Auto-resume Sol extension block 1 (60) after the original segment.
# Quota checkpoint is passed in via USO_ATUAL_PCT and CONSUMO_PCT_BLOCO_ANTERIOR.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"
TCC="$ROOT/.venv/bin/tcc-pilot"
set -a
# shellcheck disable=SC1091
source .env
set +a
LOG_DIR="$ROOT/artifacts/sol-extension"
WATCH_LOG="$LOG_DIR/ext1-watchdog.log"
RUN_LOG="$LOG_DIR/ext1-run.log"
mkdir -p "$LOG_DIR"

USO_ATUAL_PCT="${USO_ATUAL_PCT:?USO_ATUAL_PCT required}"
CONSUMO_PCT_BLOCO_ANTERIOR="${CONSUMO_PCT_BLOCO_ANTERIOR:?CONSUMO_PCT_BLOCO_ANTERIOR required}"

log() { printf '%s %s\n' "$(date -Is)" "$*" | tee -a "$WATCH_LOG"; }

count_advance() {
  "$PY" - <<'PY'
from pathlib import Path
import json
from tcc_pilot.domain import ProjectPaths
from tcc_pilot.sol_extension import expand_sol_units_for_cases, extension_block_case_ids, select_extension_case_ids
from tcc_pilot.batch_supervisor import find_completed_result
from tcc_pilot.config import load_experiment
paths = ProjectPaths(Path('.').resolve())
exp = load_experiment(paths, config_path=paths.main_experiment_config)
freeze = json.loads((paths.root / "config/main_sample_freeze_v1.0.json").read_text())
prompts = freeze["environment"]["prompts_sha256"]
ids = [str(c["id"]) for c in freeze["cases"]]
cases = extension_block_case_ids(select_extension_case_ids(freeze), "ext1")
q = expand_sol_units_for_cases(cases, all_case_ids_in_order=ids)
done = sum(
    1
    for u in q
    if find_completed_result(
        paths, u, results_dir=exp.results_dir, expected_prompts_sha256=prompts
    )
    is not None
)
print(done)
PY
}

read_stop_reason() {
  "$PY" - <<'PY'
import json
from pathlib import Path
s = Path("artifacts/sol-extension/batch-summary.json")
st = Path("artifacts/sol-extension/batch-stopped.json")
c = Path("artifacts/sol-extension/batch-complete.json")
reason = None
if s.exists():
    reason = json.loads(s.read_text()).get("stop_reason")
if reason is None and st.exists():
    reason = json.loads(st.read_text()).get("reason")
if reason is None and c.exists():
    reason = json.loads(c.read_text()).get("reason")
print(reason or "unknown")
PY
}

read_stop_at() {
  "$PY" - <<'PY'
import json
from pathlib import Path
st = Path("artifacts/sol-extension/batch-stopped.json")
if st.exists():
    at = json.loads(st.read_text()).get("at") or {}
    if at:
        print(f"{at.get('case_id')}/{at.get('condition')}/r{at.get('repetition')}")
        raise SystemExit
print("-")
PY
}

log "QUOTA uso_atual_pct=$USO_ATUAL_PCT consumo_pct_bloco_anterior=$CONSUMO_PCT_BLOCO_ANTERIOR"
attempt=0
fail_streak=0
last_at="-"
while true; do
  attempt=$((attempt + 1))
  done_n="$(count_advance || echo '?')"
  log "START attempt=$attempt ext1_advance=$done_n/60 fail_streak=$fail_streak"
  if [[ "$done_n" == "60" ]]; then
    log "DONE already 60/60"
    exit 0
  fi
  ts="$(date -u +%Y%m%dT%H%M%SZ)"
  if [[ -f "$RUN_LOG" ]]; then
    mv "$RUN_LOG" "$LOG_DIR/ext1-run-${ts}-prev.log" || true
  fi
  set +e
  PYTHONUNBUFFERED=1 "$TCC" sol-extension-run --block ext1 --confirm-spend \
    --uso-atual-pct "$USO_ATUAL_PCT" \
    --consumo-pct-bloco-anterior "$CONSUMO_PCT_BLOCO_ANTERIOR" \
    >"$RUN_LOG" 2>&1
  rc=$?
  set -e
  prev_done="$done_n"
  done_n="$(count_advance || echo '?')"
  stop_reason="$(read_stop_reason)"
  at="$(read_stop_at)"
  log "EXIT rc=$rc stop_reason=$stop_reason at=$at ext1_advance=$done_n/60"
  if [[ "$stop_reason" == "sol_extension_ext1_completed" || "$done_n" == "60" ]]; then
    log "SUCCESS sol_extension_ext1_completed"
    exit 0
  fi
  if [[ "$done_n" =~ ^[0-9]+$ && "$prev_done" =~ ^[0-9]+$ && "$done_n" -gt "$prev_done" ]]; then
    fail_streak=0
  elif [[ "$at" == "$last_at" ]]; then
    fail_streak=$((fail_streak + 1))
  else
    fail_streak=1
  fi
  last_at="$at"
  case "$stop_reason" in
    policy_or_leak|phase_count_not_4|token_stop_triggered)
      log "AUTO-RESUME after $stop_reason (sleep 5)"
      sleep 5
      continue
      ;;
    accounting_invalid)
      backoff=$(( 60 * fail_streak ))
      if [[ "$backoff" -gt 600 ]]; then backoff=600; fi
      log "AUTO-RESUME after accounting_invalid (sleep ${backoff}s streak=$fail_streak)"
      sleep "$backoff"
      continue
      ;;
  esac
  log "HARD STOP (not auto-resuming): $stop_reason"
  exit "$rc"
done
