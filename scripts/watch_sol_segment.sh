#!/usr/bin/env bash
# Auto-resume Sol original segment (60) on retriable stops until complete or hard stop.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"
TCC="$ROOT/.venv/bin/tcc-pilot"
set -a
# shellcheck disable=SC1091
source .env
set +a
LOG_DIR="$ROOT/artifacts/main-batch"
WATCH_LOG="$LOG_DIR/sol-watchdog.log"
RUN_LOG="$LOG_DIR/sol-segment-run.log"
mkdir -p "$LOG_DIR"

log() { printf '%s %s\n' "$(date -Is)" "$*" | tee -a "$WATCH_LOG"; }

count_advance() {
  "$PY" - <<'PY'
from pathlib import Path
import json
from tcc_pilot.domain import ProjectPaths
from tcc_pilot.main_queue import load_main_queue, sol_segment
from tcc_pilot.batch_supervisor import find_completed_result
from tcc_pilot.config import load_experiment
paths = ProjectPaths(Path('.').resolve())
exp = load_experiment(paths, config_path=paths.main_experiment_config)
freeze = paths.root / "config/main_sample_freeze_v1.0.json"
prompts = json.loads(freeze.read_text())["environment"]["prompts_sha256"]
q = sol_segment(load_main_queue(freeze))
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
s = Path("artifacts/main-batch/batch-summary.json")
st = Path("artifacts/main-batch/batch-stopped.json")
c = Path("artifacts/main-batch/batch-complete.json")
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
st = Path("artifacts/main-batch/batch-stopped.json")
if st.exists():
    at = json.loads(st.read_text()).get("at") or {}
    if at:
        print(f"{at.get('case_id')}/{at.get('condition')}/r{at.get('repetition')}")
        raise SystemExit
print("-")
PY
}

attempt=0
fail_streak=0
last_at="-"
while true; do
  attempt=$((attempt + 1))
  done_n="$(count_advance || echo '?')"
  log "START attempt=$attempt sol_advance=$done_n/60 fail_streak=$fail_streak"
  if [[ "$done_n" == "60" ]]; then
    log "DONE already 60/60"
    exit 0
  fi
  ts="$(date -u +%Y%m%dT%H%M%SZ)"
  if [[ -f "$RUN_LOG" ]]; then
    mv "$RUN_LOG" "$LOG_DIR/sol-segment-run-${ts}-prev.log" || true
  fi
  set +e
  PYTHONUNBUFFERED=1 "$TCC" main-run --confirm-spend --continue-sol-only >"$RUN_LOG" 2>&1
  rc=$?
  set -e
  prev_done="$done_n"
  done_n="$(count_advance || echo '?')"
  stop_reason="$(read_stop_reason)"
  at="$(read_stop_at)"
  log "EXIT rc=$rc stop_reason=$stop_reason at=$at sol_advance=$done_n/60"
  if [[ "$stop_reason" == "sol_segment_completed" || "$done_n" == "60" ]]; then
    log "SUCCESS sol_segment_completed"
    exit 0
  fi
  # Progress resets streak even if this attempt ended on a gate.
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
      # Sol sometimes finishes phases with usage=0; backoff hard instead of tight loop.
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
