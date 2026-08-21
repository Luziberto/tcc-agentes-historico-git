# Experiment baseline v1.3

Tag: **`experiment-baseline-v1.3`**  
Freeze: `config/sample_freeze_v1.3.json`  
Does **not** move: `experiment-baseline-v1.0` … `v1.2`, `pilot-complete-v1.0`

| Field | Value |
|-------|-------|
| `token_stop_metric` | **`input_plus_output`** |
| `token_stop_threshold` | **2 000 000** (sobre o total canônico) |
| `max_raw_cost_usd_per_job` | US$ 2.50 |
| Next unit | real-case-01 / **B** / luna / experimental_repetition=1 |
| Luna at freeze | 0 |

## Why v1.3 (measurement only)

SDK `total_tokens` for A-rep1 was **1 296 624** = service **651 216** + cache_write **57 558** + cache_read **587 850**.  
Cache components are already inside `input_tokens`; they must not drive the stop threshold or panel compare.

| Metric | A-rep1 | Role |
|--------|-------:|------|
| `service_total_tokens` = input+output | **651 216** | canônico / limiar / painel |
| `sdk_total_tokens` | 1 296 624 | auditoria apenas |

A/rep1 permanece **incluído** (sucesso; limiar não acionado; 651 216 no cálculo novo). Não repetir.

Não usar razão fixa 2× (depende do cache).

## Após este checkpoint

1. Autorização explícita de gasto → somente **B/rep1**
2. Avaliar → **parar antes de C**

## B/rep1 result (counted)

| Field | Value |
|-------|-------|
| Run | `20260821T153257Z-real-case-01-B-luna-r1-099cfb59` |
| Outcome | **valid_failure** (`generated_test_fails_fixed_revision`) |
| service_total_tokens | **812 563** |
| sdk_total_tokens | 1 618 106 |
| token_stop_triggered | false |
| Inclusion | analysis=true, counted_experimental_repetition=1 |

**STOP** — do not start C; do not auto-retry B.
