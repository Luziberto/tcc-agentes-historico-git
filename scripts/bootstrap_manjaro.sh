#!/usr/bin/env bash
set -euo pipefail

missing=0
for command_name in python git docker; do
  if ! command -v "$command_name" >/dev/null 2>&1; then
    echo "FALTA: $command_name"
    missing=1
  else
    echo "OK: $command_name -> $(command -v "$command_name")"
  fi
done

if [[ "$missing" -ne 0 ]]; then
  echo "Instale os itens ausentes com pacman/pamac antes de continuar."
  exit 1
fi

python - <<'PY'
import sys
if sys.version_info < (3, 10):
    raise SystemExit("Python 3.10+ é necessário")
print("OK: Python", sys.version.split()[0])
PY

docker info >/dev/null
echo "OK: o usuário atual acessa o daemon Docker"
echo "Próximo passo: python -m venv .venv && source .venv/bin/activate"

