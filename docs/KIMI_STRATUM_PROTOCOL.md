# Bloco observacional Kimi — estrato Sol (60 unidades)

**Pré-registro:** `config/kimi_stratum_v1.0.json`  
**Data:** 2026-09-21  
**Não altera:** freeze, fila 780, `results/main`, Extensão 2, GLMM Luna × Terra, `confirmatory_inclusion`.

## Pergunta

Sob o mesmo harness e os mesmos 5 casos estratificados do bloco Sol original, o Kimi K3 completa o protocolo e qual é a taxa V/F observada?

**Não** é: o Kimi substitui o Sol no contraste confirmatório de três modelos.

## Desenho

| Item | Valor |
|------|--------|
| Casos | `main-case-01`, `22`, `23`, `25`, `28` (estrato Sol congelado) |
| Condições | A–D, latin square por índice de caso (igual à fila 780) |
| Repetições | 3 |
| Total | **60** |
| Modelo | `kimi-k3`, `reasoning=high` |
| Pasta | `results/kimi-stratum/` |
| Cohort | `kimi_stratum` |

O pin Luna/Terra (`1m/medium/false`) não está disponível para este modelo. Por isso o bloco é **observacional**.

## Relação com o piloto de elegibilidade

O piloto (`eligibility-pilot-v1.0`, 8 unidades) já passou (≥75% completo, 0 bloqueios de cibersegurança). Este bloco **não** reutiliza esses registros: a fila de 60 é independente, inclusive nas células 01/23 × A/D × r1/r2.

## O que não faz

- não escreve em `results/main`
- não conta no teto canônico de 780M
- não entra no GLMM Luna × Terra
- não reabre Extensão 2 do Sol
- não promove Kimi a terceiro braço confirmatório

## Execução

```bash
for c in 22 25 28; do ./scripts/rebuild_case_images.sh main-case-$c; done
.venv/bin/python scripts/run_kimi_stratum.py --all
.venv/bin/python scripts/run_kimi_stratum.py --summary
```
