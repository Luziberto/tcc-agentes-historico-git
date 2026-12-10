#!/usr/bin/env python3
"""Recompila a monografia com Tectonic quando um .tex muda.

O latex-hot-reload do venv chama pdflatex e tenta apagar monografia.pdf.
Nesta máquina o formato pdflatex não existe, e o PDF antigo na raiz é do root.
A saída fica em output/build/.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from watchfiles import watch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "build"


def build() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    print("compilando...", flush=True)
    result = subprocess.run(
        [
            "tectonic",
            "-X",
            "compile",
            "-o",
            str(OUT),
            "-r",
            "2",
            "--keep-logs",
            "monografia.tex",
        ],
        cwd=ROOT,
    )
    if result.returncode == 0:
        print(f"pdf: {OUT / 'monografia.pdf'}", flush=True)
    else:
        print(f"falhou ({result.returncode})", flush=True)
    return result.returncode


def main() -> None:
    code = build()
    print(f"observando {ROOT} ...", flush=True)
    for changes in watch(ROOT, debounce=800, step=500, recursive=True):
        if not any(str(path).endswith(".tex") for _, path in changes):
            continue
        if any("/output/" in str(path).replace("\\", "/") for _, path in changes):
            continue
        code = build()
    sys.exit(code)


if __name__ == "__main__":
    main()
