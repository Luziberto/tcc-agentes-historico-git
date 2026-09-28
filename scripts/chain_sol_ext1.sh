#!/usr/bin/env bash
# Wait for Sol original 60/60, then start Ext1 if the quota gate passes.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PY="$ROOT/.venv/bin/python"
LOG_DIR="$ROOT/artifacts/sol-extension"
mkdir -p "$LOG_DIR"
CHAIN_LOG="$LOG_DIR/chain-ext1.log"
USO_ATUAL_PCT="${USO_ATUAL_PCT:-58}"

log() { printf '%s %s\n' "$(date -Is)" "$*" | tee -a "$CHAIN_LOG"; }

count_original() {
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
    1 for u in q
    if find_completed_result(paths, u, results_dir=exp.results_dir, expected_prompts_sha256=prompts)
)
print(done)
PY
}

log "WAIT original Sol; uso_atual_pct=$USO_ATUAL_PCT (pesquisador)"
while true; do
  n="$(count_original || echo 0)"
  log "original_advance=$n/60"
  if [[ "$n" == "60" ]]; then
    break
  fi
  sleep 30
done

read -r CONSUMO ALLOWED < <("$PY" - "$USO_ATUAL_PCT" <<'PY'
import json, sys
from pathlib import Path
from tcc_pilot.batch_gates import service_total_tokens
from tcc_pilot.domain import ProjectPaths
from tcc_pilot.main_queue import load_main_queue, sol_segment
from tcc_pilot.batch_supervisor import find_completed_result
from tcc_pilot.config import load_experiment
from tcc_pilot.sol_extension import quota_allows_next_block

uso = float(sys.argv[1])
paths = ProjectPaths(Path('.').resolve())
exp = load_experiment(paths, config_path=paths.main_experiment_config)
freeze_path = paths.root / "config/main_sample_freeze_v1.0.json"
prompts = json.loads(freeze_path.read_text())["environment"]["prompts_sha256"]
sol = 0
for unit in sol_segment(load_main_queue(freeze_path)):
    found = find_completed_result(
        paths, unit, results_dir=exp.results_dir, expected_prompts_sha256=prompts
    )
    if found is None:
        continue
    sol += service_total_tokens(json.loads((found / "record.json").read_text()))
other = 0
for rec in (paths.root / exp.results_dir).glob("*/record.json"):
    if "sol" in rec.parent.name:
        continue
    try:
        other += service_total_tokens(json.loads(rec.read_text() or "{}"))
    except (OSError, ValueError):
        continue
# Upper bound: Sol share of harness tokens, scaled by current panel %.
consumo = uso * (sol / (other + sol)) if (other + sol) else uso
ok = quota_allows_next_block(uso_atual_pct=uso, consumo_pct_bloco_anterior=consumo)
print(f"{consumo:.4f} {'yes' if ok else 'no'}")
PY
)

log "consumo_pct_bloco_anterior=$CONSUMO gate_allows=$ALLOWED"
if [[ "$ALLOWED" != "yes" ]]; then
  log "HOLD Ext1: quota gate refused"
  exit 2
fi

log "START Ext1"
export USO_ATUAL_PCT CONSUMO_PCT_BLOCO_ANTERIOR="$CONSUMO"
exec "$ROOT/scripts/watch_sol_ext1.sh"
