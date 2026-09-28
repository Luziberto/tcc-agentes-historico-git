# Bloco observacional Grok — estrato Sol (60 unidades)

**Pré-registro:** `config/grok_stratum_v1.0.json`  
**Data:** 2026-09-28  
**Não altera:** freeze, fila 780, `results/main`, Extensão 2, GLMM Luna × Terra, `confirmatory_inclusion`.

## Pergunta

Sob o mesmo harness e os mesmos 5 casos estratificados do bloco Sol original, o Grok 4.7 completa o protocolo e qual é a taxa V/F observada?

**Não** é: o Grok entra no contraste confirmatório ou no GLMM Luna × Terra.

## Desenho

| Item | Valor |
|------|--------|
| Casos | `main-case-01`, `22`, `23`, `25`, `28` (estrato Sol congelado) |
| Condições | A–D, latin square por índice de caso (igual à fila 780) |
| Repetições | 3 |
| Total | **60** |
| Modelo | `grok-4.7`, `context=256k`, `reasoning_effort=medium`, `fast=false` |
| Pasta | `results/grok-stratum/` |
| Cohort | `grok_stratum` |

O catálogo não oferece `context=1m` e lista 256k e 500k. Uma sonda anterior à fila mostrou que a rota de execução rejeita `500k`, inclusive a variante marcada como default (`500k` / `high` / `fast=true`), com a mensagem de parâmetros inválidos. O pin que a rota aceita e que permanece mais perto do confirmatório é `context=256k`, `reasoning_effort=medium`, `fast=false`. Por isso o bloco é **observacional** e **fora** do confirmatório Luna×Terra.

## Relação com Kimi e GLM

Os blocos Kimi e GLM usam o mesmo desenho de 60 unidades. As filas são **independentes**; células sobrepostas são reexecuções separadas.

## O que não faz

- não escreve em `results/main`
- não conta no teto canônico de 780M
- não entra no GLMM Luna × Terra
- não reabre Extensão 2 do Sol
- não promove Grok a braço confirmatório

## Execução

A fila de 60 é executada em três partes disjuntas, 20 cada, ao mesmo tempo.

```bash
.venv/bin/python scripts/run_grok_stratum.py --plan
./scripts/watch_grok_stratum.sh 0 3
./scripts/watch_grok_stratum.sh 1 3
./scripts/watch_grok_stratum.sh 2 3
```
