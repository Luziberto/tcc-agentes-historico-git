# Experiment baseline v1.1

Tag: **`experiment-baseline-v1.1`**  
Freeze file: `config/sample_freeze_v1.1.json`  
Supersedes (does **not** move): `experiment-baseline-v1.0`  
Harness tag: `pilot-harness-v0.4` (token stop)

| Field | Value |
|-------|-------|
| `experimental_sample_frozen` | true |
| Sample | real-case-01…03 (unchanged packages) |
| `token_stop_threshold` | 250 000 (stream usage + `run.cancel()`; may overshoot one turn) |
| First **counted** unit | real-case-01 / A / luna / experimental_repetition=1 |
| Luna at freeze | 0 |

## Why v1.1

A-exp-001 under v1.0 produced a valid model failure but violated the frozen 250 000 token/job limit without enforcement → `excluded_protocol_deviation`, `analysis_inclusion=false`, `counted_experimental_repetition=null`, `budget_inclusion=true`.

## Unchanged from v1.0

Cases, prompts (`c0127406…`), images, oracles, A–D Latin order, reps=1, US$2.50 raw cap, Docker limits, model `gpt-5.6-luna`.

## Gate

1. Do not move v1.0 or v1.1 after creation.
2. Reconfirm Cursor panel.
3. Run **only** counted A/rep1 under v1.1 with `--confirm-spend`.
4. Stop; review cost/tokens (confirm stop behavior if threshold hit); then authorize B.
