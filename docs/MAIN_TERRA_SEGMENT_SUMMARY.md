# Sumário do segmento Terra — experimento principal

**Baseline:** `main-experiment-baseline-v1.0`  
**Amostra:** `main-confirmatory-n30-v1` · freeze `config/main_sample_freeze_v1.0.json`  
**Modelo:** `gpt-5.6-terra` · variante **1m / medium / false** · limiar 2M (`input_plus_output`)  
**Fechamento operacional:** `terra_segment_completed` em 2026-09-14T13:29:44-03  
**Unidades oficiais (advance):** **360/360**  
**Protocolo completo:** **356/360** · conjunto confirmatório  
**Sucessos:** **102**, todos nas 356 de protocolo completo  
**Tokens canônicos oficiais (`service_total`):** **191 031 649**  
**Tokens do conjunto confirmatório:** **188 622 939**

Dados: [`docs/data/main_terra_units.csv`](data/main_terra_units.csv) · [`docs/data/main_terra_units.json`](data/main_terra_units.json) · [`docs/data/main_terra_aggregates.json`](data/main_terra_aggregates.json)

A unidade oficial é o diretório mais recente em `results/main/` que já passa em `evaluate_gates.advance`. `protocol_complete` exige quatro fases com status `finished`, `completed` ou `ok`. `confirmatory_inclusion` exige protocolo completo.

---

## 1. Resultado do conjunto confirmatório

| Condição | n | Sucessos | Taxa | Tokens canônicos |
|----------|--:|----------:|-----:|-----------------:|
| A — single/snapshot | 90 | 20 | 22,2% | 51 840 244 |
| B — single/history | 89 | 30 | **33,7%** | 55 800 624 |
| C — multi/snapshot | 89 | 21 | 23,6% | 39 106 096 |
| D — multi/history | 88 | 31 | **35,2%** | 41 875 975 |
| **Total** | **356** | **102** | **28,7%** | **188 622 939** |

Os n de B, C e D não são 90 porque quatro unidades oficiais ficaram com uma fase em erro e saíram deste conjunto. No conjunto oficial de 360, as taxas são A 20/90 (22,2%), B 30/90 (33,3%), C 21/90 (23,3%) e D 31/90 (34,4%), soma **102/360 (28,3%)**.

### Fatores marginais (somente protocolo completo)

| Contraste | Sucessos | Taxa |
|-----------|----------:|-----:|
| Histórico | 61/177 | **34,5%** |
| Snapshot | 41/179 | 22,9% |
| Agente único | 50/179 | 27,9% |
| Multiagentes | 52/177 | 29,4% |

Leitura descritiva: histórico fica acima de snapshot. Single e multi ficam próximos. A comparação com Luna está em [`MAIN_LUNA_TERRA_COMPARISON.md`](MAIN_LUNA_TERRA_COMPARISON.md). Isto não substitui o modelo misto do plano de análise.

---

## 2. Efeito de caso (protocolo completo)

| Caso | Projeto | CWE | Sucessos | Taxa |
|------|---------|-----|----------:|-----:|
| 28 | PyYAML | CWE-20 | 11/12 | 91,7% |
| 11 | MechanicalSoup | CWE-20 | 10/12 | 83,3% |
| 21 | Flask | CWE-539 | 10/12 | 83,3% |
| 08 | Jinja | CWE-79 | 9/12 | 75,0% |
| 30 | Uvicorn | CWE-74 | 9/12 | 75,0% |
| 18 | Bottle | CWE-93 | 8/12 | 66,7% |
| 23 | Gunicorn | CWE-444 | 8/12 | 66,7% |
| 06 | requests | CWE-200 | 7/12 | 58,3% |
| 17 | h11 | CWE-444 | 7/12 | 58,3% |
| 24 | Paramiko | CWE-345 | 7/12 | 58,3% |
| 12 | starlette | CWE-770 | 5/12 | 41,7% |
| 14 | flask-cors | CWE-346 | 4/12 | 33,3% |
| 20 | python-ecdsa | CWE-20 | 2/12 | 16,7% |
| 26 | treq | CWE-200 | 2/12 | 16,7% |
| 03 | GitPython | CWE-20 | 1/12 | 8,3% |
| 22 | Django | CWE-89 | 1/12 | 8,3% |
| 29 | lxml | CWE-79 | 1/12 | 8,3% |
| 01, 02, 04, 05, 09, 10, 13, 25, 27 | 9 projetos | — | 0/12 | 0% |
| 07, 15, 16, 19 | 4 projetos | — | 0/11 | 0% |

**13/30 casos sem sucesso** no conjunto confirmatório. Quatro desses casos têm 11 unidades porque uma repetição ficou incompleta.

---

## 3. Taxonomia

| Categoria | Oficiais (360) | Confirmatório (356) |
|-----------|---------------:|--------------------:|
| sucesso | 102 | 102 |
| `generated_test_fails_fixed_revision` | 251 | 248 |
| `oracle_or_policy_failure` | 6 | 6 |
| `no_test_generated` | 1 | 0 |

---

## 4. Quatro unidades fora do conjunto confirmatório

| Unidade | Fases | Desfecho | Tokens |
|---------|-------|----------|-------:|
| `main-case-07-D-terra-r3` | finished, finished, finished, error | `no_test_generated` | 324 345 |
| `main-case-15-B-terra-r1` | finished, error, finished, finished | falha válida | 771 049 |
| `main-case-16-D-terra-r1` | error, finished, finished, finished | falha válida | 996 012 |
| `main-case-19-C-terra-r3` | finished, error, finished, finished | falha válida | 317 304 |

Essas quatro avançaram o supervisor porque havia avaliação, mas uma fase não entregou relatório concluído. Continuam no pacote oficial, com `protocol_complete=false` e `confirmatory_inclusion=false`. Soma de tokens: **2 408 710**.

---

## 5. O que este segmento não conclui

- Estimativa do modelo misto (histórico, multiagente, modelo, intercepto de caso).
- Comparação confirmatória com Sol. Ver [`SOL_DISPOSITION.md`](SOL_DISPOSITION.md).
