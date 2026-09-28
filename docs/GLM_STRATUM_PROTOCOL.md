# Bloco observacional GLM — estrato Sol (60 unidades)

**Pré-registro:** `config/glm_stratum_v1.0.json`  
**Data:** 2026-09-21  
**Não altera:** freeze, fila 780, `results/main`, Extensão 2, GLMM Luna × Terra, `confirmatory_inclusion`.

## Pergunta

Sob o mesmo harness e os mesmos 5 casos estratificados do bloco Sol original, o GLM 5.2 completa o protocolo e qual é a taxa V/F observada?

**Não** é: o GLM substitui o Sol no contraste confirmatório de três modelos.

## Desenho

| Item | Valor |
|------|--------|
| Casos | `main-case-01`, `22`, `23`, `25`, `28` (estrato Sol congelado) |
| Condições | A–D, latin square por índice de caso (igual à fila 780) |
| Repetições | 3 |
| Total | **60** |
| Modelo | `glm-5.2`, `reasoning=high` |
| Pasta | `results/glm-stratum/` |
| Cohort | `glm_stratum` |

GLM 5.3 não está no catálogo nativo do Cursor SDK; `glm-5.2` é o pin observacional disponível com parâmetros catalogados. Por isso o bloco é **observacional** e **fora** do confirmatório Luna×Terra.

## Relação com Kimi stratum

O bloco Kimi (`kimi-stratum-v1.0`, 60 unidades) usa o mesmo desenho. As filas são **independentes**; células sobrepostas são reexecuções separadas.

## O que não faz

- não escreve em `results/main`
- não conta no teto canônico de 780M
- não entra no GLMM Luna × Terra
- não reabre Extensão 2 do Sol
- não promove GLM a terceiro braço confirmatório

## Execução

```bash
.venv/bin/python scripts/run_glm_stratum.py --plan
.venv/bin/python scripts/run_glm_stratum.py --all
.venv/bin/python scripts/run_glm_stratum.py --summary
# ou retomada automática:
./scripts/watch_glm_stratum.sh
```
