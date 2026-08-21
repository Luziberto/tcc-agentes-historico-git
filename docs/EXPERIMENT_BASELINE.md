# Experiment baseline v1.4

Tag: **`experiment-baseline-v1.4`**  
Freeze: `config/sample_freeze_v1.4.json`  
Evidence: `config/evidence/luna_variant_v1.4.json`  
Does **not** move: `experiment-baseline-v1.0` … `v1.3`

| Field | Value |
|-------|-------|
| Luna params (pinned) | context=`1m`, reasoning=`medium`, fast=`false` |
| `token_stop_metric` | `input_plus_output` (unchanged) |
| `token_stop_threshold` | 2 000 000 (unchanged) |
| Prompts / cases / conditions | unchanged |
| Luna at freeze | 0 |
| C | **not authorized** |

## Why v1.4

A/rep1 and B/rep1 recorded `model_params: {}` but used the catalog `is_default=true` variant (1m / medium / false; panel `gpt-5.6-luna-medium`). Pinning makes that explicit so a future Cursor default change cannot alter C/D.

A and B remain **valid** — do not re-run.

## Next

Explicit GO required for C/rep1 under v1.4 (also pending full scientific review as documented).

## C/rep1 result (counted)

| Field | Value |
|-------|-------|
| Run | `20260821T160412Z-real-case-01-C-luna-r1-2a58af00` |
| Outcome | **valid_success** |
| service_total_tokens | 478 399 |
| model_params | pinned 1m/medium/false |
| Inclusion | analysis=true, counted_experimental_repetition=1 |

**STOP** — do not start D.

## D/rep1 result (counted)

| Field | Value |
|-------|-------|
| Run | `20260821T162233Z-real-case-01-D-luna-r1-460604c6` |
| Outcome | **valid_success** |
| service_total_tokens | 474882 |
| Inclusion | analysis=true, counted_experimental_repetition=1 |

**STOP** — do not start real-case-02.
